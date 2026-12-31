"""Supabase authentication, profile management and private exam progress."""
from __future__ import annotations
from typing import Any
import streamlit as st
from supabase import create_client


def _config():
    try:
        return str(st.secrets["supabase"]["url"]).strip(), str(st.secrets["supabase"]["anon_key"]).strip()
    except Exception:
        return "", ""


def is_configured():
    url, key = _config()
    return bool(url and key)


def get_client():
    url, key = _config()
    if not url or not key: return None
    client = create_client(url, key)
    auth_session = st.session_state.get("account_auth_session")
    if auth_session:
        try: client.auth.set_session(auth_session.get("access_token", ""), auth_session.get("refresh_token", ""))
        except Exception:
            st.session_state.pop("account_auth_session", None); st.session_state.pop("account_user", None)
            return create_client(url, key)
    return client


def current_user(): return st.session_state.get("account_user")


def _store_auth(response: Any):
    session, user = getattr(response, "session", None), getattr(response, "user", None)
    if session is None or user is None: return False
    metadata = getattr(user, "user_metadata", None) or {}
    st.session_state["account_auth_session"] = {"access_token":session.access_token,"refresh_token":session.refresh_token}
    st.session_state["account_user"] = {"id":str(user.id),"email":user.email,"full_name":metadata.get("full_name", "")}
    return True


def sign_up(profile, password):
    client=get_client()
    if client is None: raise RuntimeError("Account service is not configured. Complete the Supabase setup first.")
    metadata={k:v for k,v in profile.items() if k not in ("profile_picture",)}
    response=client.auth.sign_up({"email":profile["email"].strip().lower(),"password":password,"options":{"data":metadata}})
    authenticated=_store_auth(response)
    if authenticated:
        save_profile(profile)
        upload_profile_picture(profile.get("profile_picture"))
    return authenticated


def sign_in(email,password):
    client=get_client()
    if client is None: raise RuntimeError("Account service is not configured. Complete the Supabase setup first.")
    response=client.auth.sign_in_with_password({"email":email.strip().lower(),"password":password})
    if not _store_auth(response): raise RuntimeError("No active session was returned. Verify your email and try again.")
    sync_profile_from_metadata()
    return current_user()


def sync_profile_from_metadata():
    user=current_user(); client=get_client()
    if not user or not client: return
    try:
        auth_user=client.auth.get_user().user
        metadata=getattr(auth_user,"user_metadata",None) or {}
        fields={k:metadata.get(k) for k in ["full_name","father_name","birthdate","gender","city","country","mobile"]}
        fields["id"]=user["id"]; fields["email"]=user["email"]
        client.table("profiles").upsert(fields).execute()
    except Exception as exc:
        st.warning(f"Your account is signed in, but profile synchronisation needs attention: {exc}")


def save_profile(profile):
    client=get_client(); user=current_user()
    if not client or not user: return
    payload={k:profile.get(k) for k in ["full_name","father_name","birthdate","gender","city","country","mobile"]}
    payload.update({"id":user["id"],"email":user["email"]})
    client.table("profiles").upsert(payload).execute()


def upload_profile_picture(uploaded_file):
    client=get_client(); user=current_user()
    if not client or not user or uploaded_file is None: return None
    ext=(uploaded_file.name.rsplit('.',1)[-1] if '.' in uploaded_file.name else 'jpg').lower()
    if ext not in {'jpg','jpeg','png','webp'}: raise ValueError("Profile picture must be JPG, PNG or WEBP.")
    path=f"{user['id']}/profile.{ext}"
    data=uploaded_file.getvalue()
    client.storage.from_("profile-pictures").upload(path,data,{"content-type":uploaded_file.type or "image/jpeg","upsert":"true"})
    url=client.storage.from_("profile-pictures").get_public_url(path)
    client.table("profiles").update({"profile_picture_url":url}).eq("id",user["id"]).execute()
    return url


def sign_out():
    client=get_client()
    try:
        if client and current_user(): client.auth.sign_out()
    finally:
        for key in ["account_auth_session","account_user","exam_active_session"]: st.session_state.pop(key,None)


def save_exam_attempt(user, session, questions, correct, by_section, percentage):
    client=get_client()
    if not client: raise RuntimeError("Account database is not configured.")
    review=[]
    for q in questions:
        selected=session.get("answers",{}).get(q["id"])
        review.append({"question_id":q["id"],"section":q.get("section",""),"topic":q.get("topic",""),"selected_index":selected,"correct_index":q.get("answer"),"is_correct":selected==q.get("answer")})
    payload={"user_id":user["id"],"exam":session["exam"],"mode":session["mode"],"correct_count":int(correct),"total_questions":len(questions),"percentage":round(float(percentage),2),"section_scores":by_section,"review":review,"auto_submitted":bool(session.get("auto_submitted",False))}
    response=client.table("exam_attempts").insert(payload).execute()
    if not response.data: raise RuntimeError("Attempt not saved. Check Supabase tables and RLS policies.")
    return str(response.data[0]["id"])


def load_exam_history(user, limit=100):
    client=get_client()
    if not client: return []
    return (client.table("exam_attempts").select("id,exam,mode,correct_count,total_questions,percentage,section_scores,created_at,auto_submitted").eq("user_id",user["id"]).order("created_at",desc=True).limit(limit).execute().data or [])


def render_account_sidebar():
    st.markdown("**YOUR ACCOUNT**")
    if not is_configured():
        st.caption("Account service needs Supabase setup. See ACCOUNT_SETUP_GUIDE.md.")
        return
    user=current_user()
    if user:
        st.success(f"Signed in: {user.get('full_name') or user.get('email')}")
        photo=st.file_uploader("Add/update profile picture",type=["jpg","jpeg","png","webp"],key="sidebar_profile_picture")
        if photo is not None and st.button("Save profile picture",key="save_profile_picture",use_container_width=True):
            try: upload_profile_picture(photo); st.success("Profile picture updated.")
            except Exception as exc: st.error(f"Could not upload profile picture: {exc}")
        if st.button("Sign out",key="account_sign_out",use_container_width=True): sign_out(); st.rerun()
        return
    login,signup=st.tabs(["Sign in","Create account"])
    with login:
        with st.form("account_login_form"):
            email=st.text_input("Email",key="login_email")
            password=st.text_input("Password",type="password",key="login_password")
            submitted=st.form_submit_button("Sign in",use_container_width=True)
        if submitted:
            try: sign_in(email,password); st.success("Signed in."); st.rerun()
            except Exception as exc: st.error(f"Unable to sign in: {exc}")
    with signup:
        with st.form("account_signup_form",clear_on_submit=True):
            full_name=st.text_input("Full name *")
            father_name=st.text_input("Father's name *")
            birthdate=st.date_input("Birthdate",value=None,min_value=__import__('datetime').date(1920,1,1))
            gender=st.selectbox("Gender",["Prefer not to say","Female","Male","Non-binary","Other"])
            city=st.text_input("City")
            country=st.text_input("Country",value="Pakistan")
            email=st.text_input("Email address *")
            mobile=st.text_input("Mobile number *",placeholder="Include country code")
            picture=st.file_uploader("Profile picture (JPG, PNG or WEBP)",type=["jpg","jpeg","png","webp"])
            password=st.text_input("Password (minimum 8 characters) *",type="password")
            confirm=st.text_input("Confirm password *",type="password")
            submitted=st.form_submit_button("Create account",use_container_width=True)
        if submitted:
            if not all([full_name.strip(),father_name.strip(),email.strip(),mobile.strip()]): st.error("Complete all required fields marked with *.")
            elif len(password)<8: st.error("Password must contain at least 8 characters.")
            elif password!=confirm: st.error("Passwords do not match.")
            elif birthdate is None: st.error("Please enter your birthdate.")
            else:
                profile={"full_name":full_name.strip(),"father_name":father_name.strip(),"birthdate":birthdate.isoformat(),"gender":gender,"city":city.strip(),"country":country.strip(),"email":email.strip().lower(),"mobile":mobile.strip(),"profile_picture":picture}
                try:
                    authenticated=sign_up(profile,password)
                    if authenticated: st.success("Account created and profile saved.")
                    else: st.success("Account created. Verify your email, then sign in to complete profile setup.")
                except Exception as exc: st.error(f"Unable to create account: {exc}")


def render_progress_page():
    st.title("My Test Dashboard")
    user=current_user()
    if not user: st.info("Sign in to view your test history and personal progress."); return
    st.write(f"Welcome, **{user.get('full_name') or user.get('email')}**.")
    try: history=load_exam_history(user)
    except Exception as exc: st.error(f"Could not load test history: {exc}"); return
    if not history: st.info("You have not submitted any tests yet. Your results will appear here after your first test."); return
    import pandas as pd
    frame=pd.DataFrame([{"Date":str(x.get("created_at",""))[:10],"Test":x.get("exam",""),"Mode":x.get("mode",""),"Score":f"{x.get('correct_count',0)}/{x.get('total_questions',0)}","Percentage":f"{float(x.get('percentage',0)):.1f}%"} for x in history])
    st.dataframe(frame,use_container_width=True,hide_index=True)
    vals=[float(x.get("percentage",0)) for x in history]
    a,b,c=st.columns(3); a.metric("Tests completed",len(history)); b.metric("Average score",f"{sum(vals)/len(vals):.1f}%"); c.metric("Best score",f"{max(vals):.1f}%")
