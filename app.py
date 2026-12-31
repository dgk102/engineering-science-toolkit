import json
import re
import ast
import math
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import pint
import streamlit as st
from exam_module import render_exam_page
from user_accounts import current_user, render_account_sidebar, render_progress_page

st.set_page_config(
    page_title="quantest | Engineering, Science & Exam Practice",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "quantest — engineering, science and examination practice."},
)

# ----------------------------- Configuration -----------------------------
DATA_FILE = Path(__file__).parent / "database" / "quantities.json"
ureg = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
Q_ = ureg.Quantity


def evaluate_formula_expression(expression, values):
    """Evaluate a restricted arithmetic expression with unit-aware values."""
    tree = ast.parse(expression, mode="eval")
    def walk(node):
        if isinstance(node, ast.Expression): return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value,(int,float)): return node.value
        if isinstance(node, ast.Name):
            if node.id in values: return values[node.id]
            if node.id == "pi": return math.pi
            raise ValueError(f"Missing input parameter: {node.id}")
        if isinstance(node, ast.BinOp):
            a,b=walk(node.left),walk(node.right)
            if isinstance(node.op,ast.Add): return a+b
            if isinstance(node.op,ast.Sub): return a-b
            if isinstance(node.op,ast.Mult): return a*b
            if isinstance(node.op,ast.Div): return a/b
            if isinstance(node.op,ast.Pow): return a**b
        if isinstance(node,ast.UnaryOp):
            v=walk(node.operand)
            if isinstance(node.op,ast.USub): return -v
            if isinstance(node.op,ast.UAdd): return v
        raise ValueError("Only +, -, ×, ÷, powers and parentheses are supported in automatic evaluation.")
    return walk(tree)

DISCIPLINE_DESCRIPTIONS = {
    "Aerospace Engineering": "Aircraft, spacecraft, flight mechanics and propulsion.",
    "Biomedical Engineering": "Engineering principles applied to biology, medicine and healthcare.",
    "Chemical Engineering": "Process engineering, transport phenomena and chemical systems.",
    "Chemistry": "Chemical substances, reactions, properties and measurements.",
    "Civil Engineering": "Infrastructure, construction materials and the built environment.",
    "Computer Science": "Computing, algorithms, information and computational systems.",
    "Electrical Engineering": "Electrical power, machines, circuits and energy systems.",
    "Electronics Engineering": "Electronic devices, components, signals and circuits.",
    "Energy Engineering": "Energy generation, conversion, storage and efficiency.",
    "Environmental Engineering": "Environmental systems, pollution control and resource management.",
    "Fluid Mechanics": "Fluid statics, fluid flow and transport behaviour.",
    "Geotechnical Engineering": "Soil mechanics, foundations and ground engineering.",
    "Industrial Engineering": "Productivity, operations, optimisation and manufacturing systems.",
    "Materials Engineering": "Material properties, behaviour, processing and selection.",
    "Mechanical Engineering": "Mechanics, machine design, dynamics and manufacturing.",
    "Physics": "Fundamental physical quantities, laws and relationships.",
    "Structural Engineering": "Structural analysis, design, loads and resistance.",
    "Surveying & Geomatics": "Measurement, positioning, mapping and spatial data.",
    "Telecommunications": "Communication systems, networks and signal transmission.",
    "Thermal Engineering": "Heat transfer, thermodynamics and thermal systems.",
}

@st.cache_data
def load_quantities():
    with DATA_FILE.open("r", encoding="utf-8") as f:
        records = json.load(f)
    frame = pd.DataFrame(records)
    for col in ["field", "name", "symbol", "si_unit", "dimension", "formula", "notes"]:
        if col not in frame:
            frame[col] = ""
        frame[col] = frame[col].fillna("").astype(str)
    return frame

df = load_quantities()
disciplines = sorted(df["field"].unique())

def slugify(value):
    value = value.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")

df["slug"] = [
    f"{slugify(row.field)}-{slugify(row['name'])}"
    for _, row in df.iterrows()
]
# Ensure every quantity has a unique URL key.
seen = {}
unique_slugs = []
for slug in df["slug"]:
    seen[slug] = seen.get(slug, 0) + 1
    unique_slugs.append(slug if seen[slug] == 1 else f"{slug}-{seen[slug]}")
df["slug"] = unique_slugs

@st.cache_data
def load_articles():
    articles_path = Path(__file__).parent / "content" / "articles.json"
    with articles_path.open("r", encoding="utf-8") as f:
        return json.load(f)

articles = load_articles()
articles_by_slug = {article["slug"]: article for article in articles}

# ----------------------------- Editorial design system -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700;800&display=swap');
:root { --ed-red:#f56a6a; --ed-ink:#3d4449; --ed-muted:#7f888f; --ed-line:#dfe2e5; --ed-soft:#f5f6f7; }
html, body, [class*="css"] { font-family:'Source Sans 3','Source Sans Pro',Arial,sans-serif; color:var(--ed-ink); }
.stApp { background:#fff; }
.block-container { max-width:1240px; padding:2.1rem 3rem 4rem; }
[data-testid="stSidebar"] { background:#f5f6f7; border-right:1px solid #e5e7e9; }
[data-testid="stSidebar"] > div:first-child { padding-top:1.7rem; }
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 { color:#3d4449; }
[data-testid="stSidebar"] [data-testid="stRadio"] > label { display:none; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:.16rem; }
[data-testid="stSidebar"] [role="radiogroup"] label { border-radius:4px; padding:.42rem .65rem; margin:0; border-left:3px solid transparent; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background:#fff; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:#fff; border-left-color:var(--ed-red); font-weight:700; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#687078; }
[data-testid="stSidebar"] hr { border-color:#dfe2e5; }
.ed-brand { font-size:1.22rem; letter-spacing:-.035em; font-weight:800; color:#3d4449; line-height:1.12; }
.ed-brand span { color:var(--ed-red); }
.ed-kicker { color:var(--ed-red); font-size:.76rem; letter-spacing:.14em; font-weight:800; text-transform:uppercase; margin:0 0 .65rem; }
.ed-topline { display:flex; justify-content:space-between; align-items:center; border-bottom:4px solid var(--ed-red); padding:0 0 .9rem; margin:0 0 2rem; }
.ed-topline .brand { font-size:1rem; font-weight:800; letter-spacing:-.025em; }
.ed-topline .tag { color:#7f888f; font-size:.78rem; letter-spacing:.08em; text-transform:uppercase; }
.ed-hero { display:grid; grid-template-columns:1.55fr .8fr; gap:2.3rem; align-items:center; padding:1rem 0 2.7rem; border-bottom:1px solid var(--ed-line); margin-bottom:2.5rem; }
.ed-hero h1 { font-size:clamp(2.7rem,5.3vw,4.8rem); line-height:.99; letter-spacing:-.055em; margin:0 0 1.2rem; font-weight:800; color:#3d4449; }
.ed-hero h1 em { color:var(--ed-red); font-style:normal; }
.ed-hero p { font-size:1.13rem; line-height:1.65; max-width:650px; color:#687078; }
.ed-hero-art { border:1px solid var(--ed-line); padding:1.35rem; background:linear-gradient(135deg,#fafafa,#f2f3f4); min-height:255px; display:flex; flex-direction:column; justify-content:space-between; }
.ed-art-mark { font-size:4rem; font-weight:800; letter-spacing:-.09em; color:var(--ed-red); line-height:1; }
.ed-art-rule { height:5px; background:var(--ed-red); width:42%; margin:.9rem 0; }
.ed-art-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:.55rem; }
.ed-art-grid div { border:1px solid #dfe2e5; background:white; padding:.65rem .5rem; font-size:.73rem; font-weight:700; text-align:center; }
.ed-section-title { border-bottom:3px solid var(--ed-red); padding-bottom:.6rem; margin:2.3rem 0 1.25rem; font-size:1.55rem; font-weight:800; letter-spacing:-.025em; }
.ed-card { border:1px solid var(--ed-line); padding:1.15rem 1.2rem; min-height:142px; background:#fff; margin-bottom:.75rem; }
.ed-card:hover { border-color:var(--ed-red); }
.ed-card .eyebrow { color:var(--ed-red); text-transform:uppercase; letter-spacing:.1em; font-size:.7rem; font-weight:800; }
.ed-card h3 { font-size:1.12rem; margin:.45rem 0 .35rem; font-weight:800; color:#3d4449; }
.ed-card p { font-size:.91rem; line-height:1.5; color:#7f888f; margin:0; }
.ed-stat { border-left:3px solid var(--ed-red); padding:.35rem .9rem; margin:.35rem 0; }
.ed-stat strong { display:block; font-size:1.75rem; line-height:1.1; color:#3d4449; }
.ed-stat span { font-size:.77rem; text-transform:uppercase; letter-spacing:.08em; color:#7f888f; }
.ed-callout { background:#f5f6f7; border-left:4px solid var(--ed-red); padding:1rem 1.2rem; margin:1rem 0; }
.ed-footer { border-top:1px solid var(--ed-line); margin-top:3rem; padding-top:1.2rem; color:#9a9fa4; font-size:.78rem; }
.ed-footer a { color:#7f888f; }
.ed-rule { border:0; border-top:1px solid var(--ed-line); margin:1.5rem 0; }
.stButton > button { border-radius:3px; border:2px solid var(--ed-red); background:var(--ed-red); color:#fff; font-weight:800; letter-spacing:.045em; text-transform:uppercase; font-size:.76rem; min-height:2.65rem; padding:.55rem 1.1rem; }
.stButton > button:hover { border-color:#e45252; background:#e45252; color:#fff; }
.stButton > button[kind="secondary"] { background:white; color:#3d4449; border-color:#dfe2e5; }
.stTextInput input,.stNumberInput input,.stTextArea textarea,.stSelectbox [data-baseweb="select"] > div { border-radius:3px!important; border-color:#dfe2e5!important; }
.stTextInput input:focus,.stNumberInput input:focus,.stTextArea textarea:focus { border-color:var(--ed-red)!important; box-shadow:0 0 0 1px var(--ed-red)!important; }
[data-testid="stMetric"] { background:#f5f6f7; border-left:3px solid var(--ed-red); border-radius:0; padding:1rem; }
[data-testid="stMetricLabel"] { color:#7f888f; text-transform:uppercase; letter-spacing:.08em; font-size:.72rem; }
[data-testid="stMetricValue"] { color:#3d4449; font-weight:800; }
[data-testid="stExpander"] { border:1px solid var(--ed-line); border-radius:3px; }
[data-testid="stAlert"] { border-radius:3px; }
hr { border-color:var(--ed-line); }
h1,h2,h3,h4 { letter-spacing:-.035em; color:#3d4449; }
h1 { font-weight:800!important; }
h2 { font-weight:800!important; }
a { color:#e65e5e; }
.small-muted { color:#7f888f; font-size:.87rem; }
.discipline-card { padding:1rem 1.1rem; border:1px solid var(--ed-line); border-radius:3px; min-height:112px; margin-bottom:.7rem; background:white; }
.quantity-symbol { font-size:1.1rem; font-weight:650; }
@media(max-width:900px) { .block-container{padding:1.4rem 1.4rem 3rem;} .ed-hero{grid-template-columns:1fr;} .ed-hero-art{min-height:190px;} }
@media(max-width:640px) { .block-container{padding-left:1rem;padding-right:1rem;} .ed-hero h1{font-size:2.6rem;} .ed-topline .tag{display:none;} }
</style>
""", unsafe_allow_html=True)

st.markdown("""<div class="ed-topline"><div class="brand">ENGINEERING <span style="color:#f56a6a">&</span> SCIENCE TOOLKIT</div><div class="tag">Reference · Calculation · Learning</div></div>""", unsafe_allow_html=True)

def formula_to_latex(formula):
    replacements = [
        ("×", r"\times "), ("÷", r"\div "), ("Δ", r"\Delta "),
        ("ρ", r"\rho "), ("π", r"\pi "), ("θ", r"\theta "),
        ("μ", r"\mu "), ("ν", r"\nu "), ("λ", r"\lambda "),
        ("ω", r"\omega "), ("σ", r"\sigma "), ("ε", r"\epsilon "),
        ("ṁ", r"\dot{m} "), ("²", "^{2}"), ("³", "^{3}"),
        ("₀", "_{0}"), ("₁", "_{1}"), ("₂", "_{2}"),
        ("ₑ", "_{e}"), ("√", r"\sqrt{}"),
    ]
    result = formula
    for old, new in replacements:
        result = result.replace(old, new)
    return result

def render_quantity(item):
    st.title(item["name"])
    st.caption(f"{item['field']}  ·  Quantity reference")
    st.divider()
    a, b, c = st.columns(3)
    a.metric("Symbol", item["symbol"] or "—")
    b.metric("SI unit", item["si_unit"] or "—")
    c.metric("Dimension", item["dimension"] or "—")
    st.subheader("Formula / relationship")
    if item["formula"].strip():
        st.latex(formula_to_latex(item["formula"]))
    else:
        st.info("No formula has been entered for this quantity.")
    st.subheader("Notes")
    st.write(item["notes"] or "No additional notes are currently available.")
    st.markdown(f"**Discipline:** {item['field']}")
    st.warning(
        "Educational reference only. Formula relationships may be simplified, "
        "context-dependent or unverified. Check assumptions, units, applicable "
        "standards and authoritative references before using them in engineering design."
    )

# Optional page query routing for direct links and browser refreshes.
requested_page = st.query_params.get("page")
valid_pages = ["Home", "Formula Library", "Disciplines", "Educational Articles", "Calculator", "Exam Mock Tests", "My Test Dashboard", "About & Disclaimer"]
legacy_page_aliases = {"Unit Converter":"Calculator", "Formula Calculator":"Calculator", "Engineering Calculators":"Calculator", "Dimensional Checker":"Calculator", "My Account & Progress":"My Test Dashboard"}
if requested_page in legacy_page_aliases:
    st.session_state["_requested_page"] = legacy_page_aliases[requested_page]
    del st.query_params["page"]
elif requested_page in valid_pages:
    st.session_state["_requested_page"] = requested_page
    del st.query_params["page"]
elif st.query_params.get("article"):
    st.session_state["_requested_page"] = "Educational Articles"
elif st.query_params.get("quantity"):
    st.session_state["_requested_page"] = "Formula Library"

# ----------------------------- Editorial navigation -----------------------------
PAGE_NAMES = [
    "Home", "Formula Library", "Disciplines", "Educational Articles",
    "Calculator", "Exam Mock Tests", "My Test Dashboard", "About & Disclaimer",
]
with st.sidebar:
    st.markdown('<div class="ed-brand"><span style="color:#f56a6a">quan</span><span style="color:#3d4449">Test</span></div>', unsafe_allow_html=True)
    st.caption("Engineering · Science · Test preparation")
    st.divider()
    st.markdown("**NAVIGATION**")
    page = st.radio("Navigate", PAGE_NAMES, index=PAGE_NAMES.index(st.session_state.get("_requested_page", "Home")) if st.session_state.get("_requested_page", "Home") in PAGE_NAMES else 0, label_visibility="collapsed")
    st.session_state["_requested_page"] = page
    st.divider()
    st.markdown("**TOOLKIT AT A GLANCE**")
    st.caption(f"{len(disciplines)} disciplines")
    st.caption(f"{len(df):,} quantity references")
    st.caption(f"{len(articles)} educational guides")
    st.caption("7 exam programmes + university entrance")
    st.divider()
    st.markdown("**QUICK ACCESS**")
    st.markdown("[Formula Library](?page=Formula%20Library)  \n[Calculator](?page=Calculator)  \n[Exam Mock Tests](?page=Exam%20Mock%20Tests)")
    st.caption("Independent educational resource")
    st.divider()
    render_account_sidebar()


# ----------------------------- Article detail route -----------------------------
article_slug = st.query_params.get("article")
if article_slug:
    article = articles_by_slug.get(article_slug)
    if not article:
        st.error("The requested educational article could not be found.")
        if st.button("Return to Articles"):
            st.query_params.clear()
            st.rerun()
    else:
        st.markdown("### **quantest**")
        if st.button("← Back to Educational Articles"):
            st.query_params.clear()
            st.rerun()
        st.title(article["title"])
        st.caption(f"{article['category']} · {article['read_time']} read")
        st.markdown(f"*{article['description']}*")
        st.write(article["intro"])
        st.divider()
        for heading, body in article["sections"]:
            st.subheader(heading)
            st.write(body)
        st.divider()
        st.subheader("Related formula references")
        st.caption("Open the relevant quantity reference in the formula library.")
        related_items = []
        for related_name in article.get("related", []):
            matches = df[df["name"].str.casefold() == related_name.casefold()]
            if not matches.empty:
                item = matches.iloc[0]
                related_items.append(
                    f"- **[{item['name']}](?quantity={quote(item['slug'])})** · "
                    f"{item['field']} · {item['symbol']} · {item['si_unit']}"
                )
        if related_items:
            st.markdown("\\n".join(related_items))
        st.info("Educational content is provided as a learning aid. Confirm equations, assumptions, units and applicable standards before using calculations in professional work.")
    st.stop()

# ----------------------------- Detail route -----------------------------
quantity_slug = st.query_params.get("quantity")
if quantity_slug:
    match = df[df["slug"] == quantity_slug]
    if match.empty:
        st.error("The requested quantity could not be found.")
        if st.button("Return to Home"):
            st.query_params.clear()
            st.rerun()
    else:
        st.markdown("### **quantest**")
        if st.button("← Back to Formula Library"):
            st.query_params.clear()
            st.rerun()
        render_quantity(match.iloc[0].to_dict())
    st.stop()

# ----------------------------- Home -----------------------------
if page == "Home":
    st.markdown('<div style="display:flex;justify-content:flex-end;align-items:center;margin:0 0 1.3rem;font-size:2rem;font-weight:800;letter-spacing:-.06em"><span style="color:#f56a6a">quan</span><span style="color:#3d4449">Test</span></div>',unsafe_allow_html=True)
    st.markdown(f"""
    <section class="ed-hero">
      <div>
        <div class="ed-kicker">A reference platform for curious minds</div>
        <h1>Learn smarter.<br>Prepare <em>confidently.</em></h1>
        <p>A focused platform for engineering and science references, practical calculations and structured preparation for competitive, university and English-language examinations.</p>
      </div>
      <div class="ed-hero-art">
        <div><div class="ed-kicker">Explore · Calculate · Learn</div><div class="ed-art-mark">E<span style="color:#3d4449">/</span>S</div><div class="ed-art-rule"></div><div style="font-size:.88rem;color:#687078;line-height:1.5">From fundamental physical quantities to applied engineering calculations.</div></div>
        <div class="ed-art-grid"><div>FORMULAS</div><div>TOOLS</div><div>EXAMS</div></div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    stat_cols = st.columns(4)
    stats = [(len(disciplines), "Disciplines"), (len(df), "Quantity records"), (len(articles), "Learning guides"), (8, "Exam categories")]
    for col, (value, label) in zip(stat_cols, stats):
        with col:
            st.markdown(f'<div class="ed-stat"><strong>{value:,}</strong><span>{label}</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="ed-section-title">Find what you need</div>', unsafe_allow_html=True)
    home_search = st.text_input("Search formulas, quantities and units", placeholder="Try voltage, pressure, Reynolds number, W, Pa…", label_visibility="collapsed", key="home_search")
    if home_search.strip():
        term = home_search.strip().lower()
        searchable = df[["name", "symbol", "si_unit", "dimension", "formula", "notes", "field"]].astype(str)
        mask = searchable.apply(lambda col: col.str.contains(re.escape(term), case=False, na=False)).any(axis=1)
        results = df[mask].head(10)
        if results.empty:
            st.info("No matching quantities found. Try another search term.")
        else:
            for _, item in results.iterrows():
                st.markdown(f"**[{item['name']}](?quantity={quote(item['slug'])})** · {item['field']} · {item['symbol']} · {item['si_unit']}")

    st.markdown('<div class="ed-section-title">Explore the toolkit</div>', unsafe_allow_html=True)
    feature_data = [
        ("REFERENCE LIBRARY", "Formula Library", "Search physical quantities, symbols, SI units, dimensions and formula relationships."),
        ("DISCIPLINES", "20 Engineering & Science Fields", "Browse a structured catalogue across engineering, applied science and physics."),
        ("CALCULATOR", "One Calculation Workspace", "Use the searchable unit converter or select from 500 formula references."),
        ("REFERENCE", "20 Disciplines", "Explore scientific and engineering quantities across 20 subject areas."),
        ("LEARNING", "Educational Articles", "Read concise explanations, worked examples and related formula references."),
        ("EXAM PREPARATION", "Eight Exam Categories", "Prepare for GMAT, GRE, IELTS, PTE, Duolingo, CSS, NTS and university entrance tests."),
    ]
    for row in range(0, len(feature_data), 3):
        cols = st.columns(3)
        for col, item in zip(cols, feature_data[row:row+3]):
            with col:
                st.markdown(f'<div class="ed-card"><div class="eyebrow">{item[0]}</div><h3>{item[1]}</h3><p>{item[2]}</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="ed-section-title">Choose your examination</div>', unsafe_allow_html=True)
    exam_tiles=[("GMAT","Business-school admissions preparation."),("GRE","Graduate admissions and academic readiness."),("IELTS","International English proficiency preparation."),("PTE","Computer-based English proficiency practice."),("Duolingo","Flexible English proficiency test preparation."),("CSS","Pakistan's competitive civil service examination."),("NTS","National Testing Service test preparation."),("University Entrance Exams","Engineering and science admission tests at Pakistani universities.")]
    for row in range(0,len(exam_tiles),4):
        cols=st.columns(4)
        for col,(name,desc) in zip(cols,exam_tiles[row:row+4]):
            with col:
                st.markdown(f'<div class="ed-card"><div class="eyebrow">EXAM PREPARATION</div><h3>{name}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
                if st.button('Explore '+name,key='home_exam_'+slugify(name),use_container_width=True): st.session_state['_requested_page']='Exam Mock Tests'; st.rerun()
    st.markdown('<div class="ed-section-title">Why prepare with quantest?</div>',unsafe_allow_html=True)
    reasons=[("Structured practice","Find exam preparation organised by examination and subject."),("Track your progress","Create an account and review your test history and scores."),("Learn from results","Review submitted answers and explanations where question formats support automated scoring."),("One learning workspace","Access engineering references, calculators and examination preparation in one place.")]
    reason_cols=st.columns(2)
    for i,(title,desc) in enumerate(reasons):
        with reason_cols[i%2]: st.markdown(f'<div class="ed-card"><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)

    st.markdown('<div class="ed-section-title">From the learning library</div>', unsafe_allow_html=True)
    article_cols = st.columns(2)
    for i, article in enumerate(articles[:4]):
        with article_cols[i % 2]:
            st.markdown(f'<div class="ed-card"><div class="eyebrow">{article["category"]} · {article["read_time"]}</div><h3>{article["title"]}</h3><p>{article["description"]}</p></div>', unsafe_allow_html=True)
            st.markdown(f'[Read article →](?article={quote(article["slug"])})')
    st.markdown('<div class="ed-callout"><strong>Engineering note.</strong> This toolkit is an educational reference. Check assumptions, units, standards and authoritative sources before applying calculations to professional or safety-critical work.</div>', unsafe_allow_html=True)
    st.markdown('<div class="ed-section-title">Feedback &amp; corrections</div><p class="small-muted">Help improve the reference library. If you find an incorrect formula, unit, explanation or broken link, report the page and include an authoritative reference through the GitHub repository issue tracker hosting this website.</p>', unsafe_allow_html=True)

# ----------------------------- Formula Library -----------------------------
elif page == "Formula Library":
    st.title("Formula Library")
    st.caption("Search the quantity catalogue by name, symbol, unit, dimension, formula, notes or discipline.")
    left, right = st.columns([1, 2])
    with left:
        selected_field = st.selectbox("Discipline", ["All disciplines"] + disciplines)
    with right:
        search = st.text_input("Search", placeholder="e.g. voltage, Reynolds number, stress, kPa")
    filtered = df.copy()
    if selected_field != "All disciplines":
        filtered = filtered[filtered["field"] == selected_field]
    if search.strip():
        term = re.escape(search.strip())
        columns = ["name", "symbol", "si_unit", "dimension", "formula", "notes", "field"]
        mask = filtered[columns].apply(
            lambda col: col.str.contains(term, case=False, na=False)
        ).any(axis=1)
        filtered = filtered[mask]
    st.caption(f"{len(filtered):,} matching quantity references")
    if filtered.empty:
        st.info("No matches. Try a different search or select another discipline.")
    else:
        for _, item in filtered.iterrows():
            with st.container(border=True):
                top1, top2 = st.columns([4, 1])
                with top1:
                    st.markdown(f"**{item['name']}**")
                    st.caption(f"{item['field']} · Symbol: {item['symbol']} · SI unit: {item['si_unit']}")
                with top2:
                    st.markdown(f"[Open quantity ↗](?quantity={quote(item['slug'])})")
                if item["formula"]:
                    st.latex(formula_to_latex(item["formula"]))
                if item["notes"]:
                    st.write(item["notes"])

# ----------------------------- Discipline directory -----------------------------
elif page == "Disciplines":
    st.title("Disciplines")
    st.caption("Browse all 20 science and engineering categories.")
    chosen = st.selectbox("Choose a discipline", disciplines)
    subset = df[df["field"] == chosen]
    st.subheader(chosen)
    st.write(DISCIPLINE_DESCRIPTIONS.get(chosen, "Browse quantities in this discipline."))
    st.caption(f"{len(subset)} quantity references")
    for _, item in subset.iterrows():
        st.markdown(
            f"- **[{item['name']}](?quantity={quote(item['slug'])})** "
            f"({item['symbol']}; {item['si_unit']})"
        )

# ----------------------------- Educational Articles -----------------------------
elif page == "Educational Articles":
    st.title("Engineering & Science Articles")
    st.write("Practical explanations, worked examples and links to related quantity references.")
    st.caption(f"{len(articles)} educational guides currently available")
    category_filter = st.selectbox(
        "Filter by topic",
        ["All topics"] + sorted({article["category"] for article in articles}),
    )
    selected_articles = articles if category_filter == "All topics" else [
        article for article in articles if article["category"] == category_filter
    ]
    for article in selected_articles:
        with st.container(border=True):
            st.markdown(f"### [{article['title']}](?article={quote(article['slug'])})")
            st.write(article["description"])
            st.caption(f"{article['category']} · {article['read_time']}")
    st.info("New articles and worked examples will be added in future content updates.")

# ----------------------------- Unit Converter -----------------------------
elif page == "Calculator":
    st.title("Calculator")
    st.write("Convert units or calculate engineering quantities using the searchable reference library.")
    tile1, tile2 = st.columns(2)
    with tile1:
        st.markdown('<div class="ed-card"><div class="eyebrow">UNIT SYSTEMS</div><h3>Unit Converter</h3><p>Search and convert across SI, imperial and other supported units.</p></div>',unsafe_allow_html=True)
    with tile2:
        st.markdown('<div class="ed-card"><div class="eyebrow">FORMULA ENGINE</div><h3>Formula Calculator</h3><p>Select from 500 formula references and enter the required parameters.</p></div>',unsafe_allow_html=True)
    tool=st.radio("Select calculator",["Unit Converter","Formula Calculator"],horizontal=True,label_visibility="collapsed",key="calculator_tool")
    st.divider()
    if tool == "Unit Converter":
        st.subheader("Unit Converter")
        st.caption("Both unit selectors are searchable. Select compatible units to convert.")
        all_units=sorted({str(x) for x in ureg._units.keys()})
        # Common aliases are included to make common choices easier to discover.
        preferred=["meter","kilometer","centimeter","millimeter","foot","inch","mile","yard","kilogram","gram","pound","second","minute","hour","kelvin","degC","degF","ampere","volt","kilovolt","ohm","watt","kilowatt","megawatt","joule","kilojoule","pascal","kilopascal","bar","psi","liter","milliliter","meter ** 3","liter / second","meter / second"]
        all_units=sorted(set(all_units+preferred),key=str.casefold)
        c1,c2=st.columns(2)
        with c1: from_unit=st.selectbox("From unit",all_units,index=all_units.index("meter") if "meter" in all_units else 0,key="uc_from")
        with c2: to_unit=st.selectbox("To unit",all_units,index=all_units.index("foot") if "foot" in all_units else 0,key="uc_to")
        value=st.number_input("Value",value=1.0,format="%.10g",key="uc_value")
        if st.button("Convert units",type="primary",key="uc_convert"):
            try:
                result=Q_(value,ureg.parse_units(from_unit)).to(ureg.parse_units(to_unit))
                st.success(f"{value:.10g} {from_unit} = {result.magnitude:.10g} {to_unit}")
                st.caption(f"Dimensionality: {ureg.parse_units(from_unit).dimensionality}")
            except pint.errors.DimensionalityError:
                st.error("These units have incompatible dimensions and cannot be converted directly.")
            except Exception as exc: st.error(f"Conversion failed: {exc}")
    else:
        st.subheader("Formula Calculator")
        st.caption("Browse all 500 formula records. The selected reference and its notes remain visible alongside the input panel.")
        options=list(range(len(df)))
        selected_idx=st.selectbox("Select a formula (search by typing its name, symbol or field)",options,format_func=lambda i:f"{df.iloc[i]['field']} · {df.iloc[i]['name']} ({df.iloc[i]['symbol']}) — {df.iloc[i]['formula']}",key="fc_formula")
        item=df.iloc[selected_idx].to_dict()
        left,right=st.columns([1.45,1],gap="large")
        with right:
            st.markdown("### Formula reference")
            st.markdown(f"**{item['name']}** · {item['field']}")
            st.markdown(f"**Formula:** `{item['formula']}`")
            st.markdown(f"**SI unit:** `{item['si_unit'] or 'Not specified'}`")
            st.markdown(f"**Dimensions:** `{item['dimension'] or 'Not specified'}`")
            st.info(item['notes'] or "No additional notes are available for this reference.")
        with left:
            st.markdown("### Enter parameters")
            # Infer candidate input symbols from the right-hand side of the first equality.
            raw=item['formula'].split(';')[0]
            rhs=raw.split('=',1)[1] if '=' in raw else ''
            tokens=re.findall(r'[A-Za-z][A-Za-z0-9_]*|rho|omega|theta|sigma|lambda|phi|pi',rhs)
            stop={'cos','sin','tan','sqrt','log','exp','otherwise','measured','see','the','quantity','definition','and','or','by','for','of','to','with','applicable','discipline','standard','single','universal','formula'}
            variables=[]
            for token in tokens:
                if token.lower() not in stop and token not in variables and token.lower() not in {'pi'}: variables.append(token)
            variables=variables[:6]
            if not variables:
                st.warning("This formula record does not contain a directly calculable expression. Use the formula reference and notes as guidance, or choose another formula.")
            else:
                st.caption("Enter each parameter and its unit. Addition and subtraction require compatible dimensions; multiplication, division and powers propagate dimensions.")
                vals={}; cols=st.columns(2)
                for j,var in enumerate(variables):
                    with cols[j%2]:
                        number=st.number_input(f"{var} value",value=1.0,key=f"qf_val_{selected_idx}_{var}")
                        unit=st.text_input(f"{var} unit",value="dimensionless",key=f"qf_unit_{selected_idx}_{var}")
                        try: vals[var]=Q_(number,ureg.parse_units(unit))
                        except Exception as exc: st.error(f"Invalid unit for {var}: {exc}")
                expression=(rhs.replace("×","*").replace("÷","/").replace("·","*")
                    .replace("²","**2").replace("³","**3").replace("−","-").strip())
                expression=re.sub(r"\bcos\b|\bsin\b|\btan\b", "", expression)
                expression=st.text_input("Calculation expression (editable)",value=expression,key=f"qf_expr_{selected_idx}",help="The expression is prefilled from the selected formula where possible. You can correct notation before calculating.")
                if st.button("Calculate formula",type="primary",key=f"qf_check_{selected_idx}"):
                    try:
                        result=evaluate_formula_expression(expression,vals)
                        if not isinstance(result,pint.Quantity): result=Q_(result,ureg.dimensionless)
                        st.success(f"Calculated result: {result:~.8g}")
                        st.caption(f"Calculated dimensionality: {result.dimensionality}")
                    except Exception as exc:
                        st.error(f"This formula could not be evaluated automatically: {exc}")
                        st.info("Check the expression and parameter symbols. Some records describe multiple cases or require context-specific assumptions.")
        with st.expander("Additional engineering calculators and dimensional checker"):
            quick_tool=st.selectbox("Select an additional tool",["Ohm's law","DC electrical power","Three-phase real power","Rectangle area","Average normal stress","Volumetric flow rate","Mass density","Kinetic energy","Dimensional compatibility check"],key="quick_engineering_tool")
            if quick_tool == "Ohm's law":
                current=st.number_input("Current (A)",value=5.0,key="quick_ohm_i"); resistance=st.number_input("Resistance (Ω)",value=10.0,key="quick_ohm_r")
                if st.button("Calculate voltage",key="quick_ohm_go"): st.success(f"Voltage = {current*resistance:.6g} V")
            elif quick_tool == "DC electrical power":
                voltage=st.number_input("Voltage (V)",value=24.0,key="quick_dc_v"); current=st.number_input("Current (A)",value=5.0,key="quick_dc_i")
                if st.button("Calculate DC power",key="quick_dc_go"): st.success(f"Power = {voltage*current:.6g} W")
            elif quick_tool == "Three-phase real power":
                voltage=st.number_input("Line voltage (V)",value=400.0,key="quick_3p_v"); current=st.number_input("Line current (A)",value=10.0,key="quick_3p_i"); pf=st.number_input("Power factor",min_value=0.0,max_value=1.0,value=0.9,key="quick_3p_pf")
                if st.button("Calculate three-phase power",key="quick_3p_go"): st.success(f"Real power = {math.sqrt(3)*voltage*current*pf/1000:.6g} kW (balanced system assumption)")
            elif quick_tool == "Rectangle area":
                length=st.number_input("Length (m)",value=10.0,key="quick_rect_l"); width=st.number_input("Width (m)",value=5.0,key="quick_rect_w")
                if st.button("Calculate area",key="quick_rect_go"): st.success(f"Area = {length*width:.6g} m²")
            elif quick_tool == "Average normal stress":
                force=st.number_input("Axial force (N)",value=10000.0,key="quick_stress_f"); area=st.number_input("Area (mm²)",min_value=0.000001,value=100.0,key="quick_stress_a")
                if st.button("Calculate stress",key="quick_stress_go"): st.success(f"Average stress = {force/area:.6g} MPa")
            elif quick_tool == "Volumetric flow rate":
                area=st.number_input("Flow area (m²)",value=0.05,key="quick_flow_a"); velocity=st.number_input("Average velocity (m/s)",value=2.0,key="quick_flow_v")
                if st.button("Calculate flow rate",key="quick_flow_go"): st.success(f"Flow rate = {area*velocity:.6g} m³/s")
            elif quick_tool == "Mass density":
                mass=st.number_input("Mass (kg)",value=100.0,key="quick_density_m"); volume=st.number_input("Volume (m³)",min_value=0.000001,value=0.05,key="quick_density_v")
                if st.button("Calculate density",key="quick_density_go"): st.success(f"Density = {mass/volume:.6g} kg/m³")
            elif quick_tool == "Kinetic energy":
                mass=st.number_input("Mass (kg)",value=10.0,key="quick_ke_m"); velocity=st.number_input("Speed (m/s)",value=3.0,key="quick_ke_v")
                if st.button("Calculate kinetic energy",key="quick_ke_go"): st.success(f"Kinetic energy = {0.5*mass*velocity**2:.6g} J")
            else:
                ca,cb=st.columns(2)
                with ca: unit_a=st.text_input("First unit",value="newton",key="quick_dim_a")
                with cb: unit_b=st.text_input("Second unit",value="kg*m/s^2",key="quick_dim_b")
                if st.button("Check dimensional compatibility",key="quick_dim_go"):
                    try:
                        ua,ub=ureg.parse_units(unit_a),ureg.parse_units(unit_b)
                        if ua.dimensionality == ub.dimensionality: st.success(f"Compatible dimensions: {ua.dimensionality}")
                        else: st.error(f"Incompatible dimensions: {ua.dimensionality} versus {ub.dimensionality}")
                    except Exception as exc: st.error(f"Invalid unit expression: {exc}")
    st.markdown('<div class="ed-callout"><strong>Engineering note.</strong> Formula records are educational references and may be simplified or context-dependent. Verify equations and assumptions before professional use.</div>',unsafe_allow_html=True)

# ----------------------------- Exam Mock Tests -----------------------------
elif page == "Exam Mock Tests":
    render_exam_page(user=current_user())

# ----------------------------- Account & Progress -----------------------------
elif page == "My Test Dashboard":
    render_progress_page()

# ----------------------------- About -----------------------------
elif page == "About & Disclaimer":
    st.title("About quantest")
    st.write(
        "quantest is an educational reference application for "
        "scientific and engineering quantities, formula relationships, SI units and unit conversions."
    )
    st.subheader("What is included?")
    st.markdown(
        "- Searchable library of 500 quantity records.\n"
        "- 20 science and engineering disciplines.\n"
        "- Individual quantity reference pages.\n"
        "- Unit conversion using the Pint Python library.\n"
        "- Separate question banks for GMAT, GRE, IELTS, PTE, Duolingo, CSS, NTS and Pakistani university entrance exams.\n"
        "- User accounts with personal profiles and private saved exam history and progress."
    )
    st.subheader("Feedback and corrections")
    st.write("For corrections, content suggestions or reports of broken links, open an issue in the GitHub repository hosting this website. Please include the page name, the issue found and an authoritative source where possible.")
    st.subheader("Engineering disclaimer")
    st.warning(
        "This application is an educational and preliminary reference tool. The listed "
        "formula relationships, notes and dimensional representations have not all been "
        "independently validated. Some relationships are simplified, empirical, "
        "context-dependent or incomplete. Do not use this application as the sole basis "
        "for engineering design, safety-critical decisions, construction, procurement or "
        "regulatory compliance. Verify equations, assumptions, units, boundary conditions "
        "and applicable standards using authoritative textbooks, technical references, "
        "design codes and qualified professional judgement."
    )
    st.caption("Unit conversions are handled by Pint. Conversion results should still be checked for context and suitability.")


# ----------------------------- Editorial footer -----------------------------
st.markdown("""
<div class="ed-footer">
  <strong>quantest</strong><br>
  Independent educational reference platform. Verify all technical information before professional use.<br><br>
  Design adapted from <a href="https://html5up.net/editorial" target="_blank" rel="noopener">Editorial by HTML5 UP</a> · Licensed under <a href="https://html5up.net/license" target="_blank" rel="noopener">CCA 3.0</a>.<br>
  © Engineering &amp; Science Toolkit. All rights reserved for original content.
</div>
""", unsafe_allow_html=True)
