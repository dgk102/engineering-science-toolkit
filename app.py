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

st.set_page_config(
    page_title="Engineering & Science Toolkit | Engineering Reference & Calculators",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Engineering & Science Toolkit — an independent educational reference platform."},
)

# ----------------------------- Configuration -----------------------------
DATA_FILE = Path(__file__).parent / "database" / "quantities.json"
ureg = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
Q_ = ureg.Quantity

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
valid_pages = ["Home", "Formula Library", "Disciplines", "Educational Articles", "Unit Converter", "Formula Calculator", "Engineering Calculators", "Dimensional Checker", "Exam Mock Tests", "About & Disclaimer"]
if requested_page in valid_pages:
    st.session_state["_requested_page"] = requested_page
    del st.query_params["page"]
elif st.query_params.get("article"):
    st.session_state["_requested_page"] = "Educational Articles"
elif st.query_params.get("quantity"):
    st.session_state["_requested_page"] = "Formula Library"

# ----------------------------- Editorial navigation -----------------------------
PAGE_NAMES = [
    "Home", "Formula Library", "Disciplines", "Educational Articles",
    "Unit Converter", "Formula Calculator", "Engineering Calculators",
    "Dimensional Checker", "Exam Mock Tests", "About & Disclaimer",
]
with st.sidebar:
    st.markdown('<div class="ed-brand">ENGINEERING<br><span>& SCIENCE</span><br>TOOLKIT</div>', unsafe_allow_html=True)
    st.caption("A practical reference for engineering, science and learning.")
    st.divider()
    st.markdown("**NAVIGATION**")
    page = st.radio("Navigate", PAGE_NAMES, index=PAGE_NAMES.index(st.session_state.get("_requested_page", "Home")) if st.session_state.get("_requested_page", "Home") in PAGE_NAMES else 0, label_visibility="collapsed")
    st.session_state["_requested_page"] = page
    st.divider()
    st.markdown("**TOOLKIT AT A GLANCE**")
    st.caption(f"{len(disciplines)} disciplines")
    st.caption(f"{len(df):,} quantity references")
    st.caption(f"{len(articles)} educational guides")
    st.caption("5 exam practice banks")
    st.divider()
    st.markdown("**QUICK ACCESS**")
    st.markdown("[Formula Library](?page=Formula%20Library)  \n[Unit Converter](?page=Unit%20Converter)  \n[Exam Mock Tests](?page=Exam%20Mock%20Tests)")
    st.caption("Independent educational resource")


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
        st.markdown("### 📐 Engineering & Science Toolkit")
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
        st.markdown("### 📐 Engineering & Science Toolkit")
        if st.button("← Back to Formula Library"):
            st.query_params.clear()
            st.rerun()
        render_quantity(match.iloc[0].to_dict())
    st.stop()

# ----------------------------- Home -----------------------------
if page == "Home":
    st.markdown(f"""
    <section class="ed-hero">
      <div>
        <div class="ed-kicker">A reference platform for curious minds</div>
        <h1>Understand the <em>science.</em><br>Apply the engineering.</h1>
        <p>Explore engineering quantities, formula relationships, unit conversions, practical calculators and exam preparation resources — organised in one accessible toolkit.</p>
      </div>
      <div class="ed-hero-art">
        <div><div class="ed-kicker">Explore · Calculate · Learn</div><div class="ed-art-mark">E<span style="color:#3d4449">/</span>S</div><div class="ed-art-rule"></div><div style="font-size:.88rem;color:#687078;line-height:1.5">From fundamental physical quantities to applied engineering calculations.</div></div>
        <div class="ed-art-grid"><div>FORMULAS</div><div>TOOLS</div><div>EXAMS</div></div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    stat_cols = st.columns(4)
    stats = [(len(disciplines), "Disciplines"), (len(df), "Quantity records"), (len(articles), "Learning guides"), (5, "Exam programmes")]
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
        ("CALCULATION", "Engineering Calculators", "Solve common electrical, mechanical, structural and fluid calculations."),
        ("UNIT SYSTEMS", "Unit Converter", "Convert compatible units and check dimensional consistency."),
        ("LEARNING", "Educational Articles", "Read concise explanations, worked examples and related formula references."),
        ("EXAM PREPARATION", "Exam Mock Tests", "Practise original GRE, LSAT, SAT, ACT and GMAT questions with explanations."),
    ]
    for row in range(0, len(feature_data), 3):
        cols = st.columns(3)
        for col, item in zip(cols, feature_data[row:row+3]):
            with col:
                st.markdown(f'<div class="ed-card"><div class="eyebrow">{item[0]}</div><h3>{item[1]}</h3><p>{item[2]}</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="ed-section-title">Browse disciplines</div>', unsafe_allow_html=True)
    discipline_cols = st.columns(2)
    for i, field in enumerate(disciplines):
        count = int((df["field"] == field).sum())
        with discipline_cols[i % 2]:
            st.markdown(f'<div class="discipline-card"><strong>{field}</strong><br><span class="small-muted">{count} quantity references</span><br><span class="small-muted">{DISCIPLINE_DESCRIPTIONS.get(field, "Browse quantities in this discipline.")}</span></div>', unsafe_allow_html=True)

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
elif page == "Unit Converter":
    st.title("Unit Converter")
    st.write("Convert values between compatible units. The converter checks dimensional compatibility before conversion.")
    value = st.number_input("Value to convert", value=1.0, format="%.10g")
    c1, c2 = st.columns(2)
    with c1:
        from_unit = st.text_input("From unit", value="meter", help="Examples: m, km, kg, kW, bar, psi, degC")
    with c2:
        to_unit = st.text_input("To unit", value="foot", help="Enter a compatible target unit.")
    if st.button("Convert", type="primary", key="unit_convert"):
        try:
            source_unit = ureg.parse_units(from_unit.strip())
            target_unit = ureg.parse_units(to_unit.strip())
            source_dim = source_unit.dimensionality
            target_dim = target_unit.dimensionality
            if source_dim != target_dim:
                st.error(f"Incompatible dimensions: {source_dim} cannot be converted to {target_dim}.")
            else:
                result = Q_(value, source_unit).to(target_unit)
                st.success(f"{value:.10g} {source_unit:~} = {result.magnitude:.10g} {target_unit:~}")
                st.markdown("**Calculation explanation**")
                st.write(f"The input quantity has dimensionality `{source_dim}`. The target unit has the same dimensionality, so Pint applies the appropriate scale and offset conversion.")
        except Exception as exc:
            st.error(f"Could not perform conversion. Check the unit spelling and value. Details: {exc}")

# ----------------------------- Formula Calculator -----------------------------
elif page == "Formula Calculator":
    st.title("Formula Calculator")
    st.write("Evaluate a mathematical expression using values with units. Addition and subtraction require compatible dimensions; multiplication and division combine dimensions.")
    st.info("Use Python-style expression syntax: `V * I`, `m * a`, `0.5 * rho * v**2`. Supported operators are +, -, *, / and **. Use `sqrt(x)` for square roots.")
    formula_presets = {
        "Electrical power: P = V × I": "V * I",
        "Ohm's law: V = I × R": "I * R",
        "Kinetic energy: E = 0.5 × m × v²": "0.5 * m * v**2",
        "Density: rho = m / volume": "m / volume",
        "Pressure: p = F / A": "F / A",
        "Flow rate: Q = A × v": "A * v",
        "Mechanical power: P = torque × angular velocity": "torque * omega",
        "Custom expression": "",
    }
    selected_formula = st.selectbox("Choose a formula", list(formula_presets))
    expression = st.text_input("Formula expression", value=formula_presets[selected_formula], help="Variables must be names such as V, I, R, m, v, F, A.")
    def safe_eval(node, values):
        if isinstance(node, ast.Expression):
            return safe_eval(node.body, values)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in values:
                return values[node.id]
            if node.id == "pi":
                return math.pi
            if node.id == "e":
                return math.e
            raise ValueError(f"Unknown variable: {node.id}")
        if isinstance(node, ast.BinOp):
            left, right = safe_eval(node.left, values), safe_eval(node.right, values)
            if isinstance(node.op, ast.Add): return left + right
            if isinstance(node.op, ast.Sub): return left - right
            if isinstance(node.op, ast.Mult): return left * right
            if isinstance(node.op, ast.Div): return left / right
            if isinstance(node.op, ast.Pow): return left ** right
            raise ValueError("Unsupported mathematical operator.")
        if isinstance(node, ast.UnaryOp):
            value = safe_eval(node.operand, values)
            if isinstance(node.op, ast.USub): return -value
            if isinstance(node.op, ast.UAdd): return value
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt" and len(node.args) == 1:
            return safe_eval(node.args[0], values) ** 0.5
        raise ValueError("Unsupported expression element. Use variables, numbers, +, -, *, /, ** and sqrt().")
    try:
        parsed = ast.parse(expression, mode="eval")
        allowed_names = set()
        for node in ast.walk(parsed):
            if isinstance(node, ast.Name) and node.id not in {"sqrt", "pi", "e"}:
                allowed_names.add(node.id)
        if not expression.strip():
            st.warning("Enter a formula expression to continue.")
        else:
            st.markdown("**Input variables**")
            st.caption("Enter a numerical value and its unit for each variable. Use `dimensionless` for a pure number.")
            values = {}
            input_cols = st.columns(2)
            for idx, variable in enumerate(sorted(allowed_names)):
                with input_cols[idx % 2]:
                    v1, v2 = st.columns([1, 1])
                    with v1:
                        number = st.number_input(f"{variable} value", value=1.0, key=f"formula_val_{variable}", format="%.8g")
                    with v2:
                        unit = st.text_input(f"{variable} unit", value="dimensionless", key=f"formula_unit_{variable}")
                    try:
                        values[variable] = Q_(number, ureg.parse_units(unit.strip()))
                    except Exception as unit_error:
                        st.error(f"Invalid unit for {variable}: {unit_error}")
            output_unit = st.text_input("Optional result unit", value="", help="Leave blank to display the result in its calculated units.")
            if st.button("Calculate formula", type="primary"):
                try:
                    result = safe_eval(parsed, values)
                    if not isinstance(result, pint.Quantity):
                        result = Q_(result, ureg.dimensionless)
                    st.success(f"Result: {result:~.8g}")
                    st.markdown("**Calculation explanation**")
                    st.write(f"Evaluated expression: `{expression}`")
                    st.write("Each input was represented as a unit-aware quantity. The unit library checked dimensional compatibility during arithmetic.")
                    if output_unit.strip():
                        target = ureg.parse_units(output_unit.strip())
                        converted = result.to(target)
                        st.write(f"Converted result: **{converted:~.8g}**")
                    st.caption(f"Result dimensionality: `{result.dimensionality}`")
                except pint.errors.DimensionalityError as exc:
                    st.error(f"Dimensional incompatibility: {exc}")
                except ZeroDivisionError:
                    st.error("Division by zero is not permitted.")
                except Exception as exc:
                    st.error(f"Calculation could not be completed: {exc}")
    except SyntaxError as exc:
        st.error(f"Formula syntax error: {exc}")

# ----------------------------- Engineering Calculators -----------------------------
elif page == "Engineering Calculators":
    st.title("Engineering Calculators")
    st.write("A set of practical preliminary calculators. Each tool displays the governing relationship, inputs and units.")
    calculator = st.selectbox("Select calculator", [
        "Ohm's law",
        "DC electrical power",
        "Three-phase electrical power",
        "Rectangle area",
        "Normal stress",
        "Fluid volumetric flow rate",
        "Mass density",
        "Kinetic energy",
    ])
    def show_result(title, equation, result, explanation, caveat=None):
        st.success(f"{title}: {result:~.8g}")
        st.markdown(f"**Governing relationship:** `{equation}`")
        st.markdown("**Calculation explanation**")
        st.write(explanation)
        if caveat:
            st.info(caveat)
    if calculator == "Ohm's law":
        st.subheader("Ohm's law")
        st.latex(r"V = I R")
        mode = st.radio("Calculate", ["Voltage (V)", "Current (I)", "Resistance (R)"], horizontal=True)
        units = {"Voltage (V)": ("Current", "A", "Resistance", "ohm"),
                 "Current (I)": ("Voltage", "V", "Resistance", "ohm"),
                 "Resistance (R)": ("Voltage", "V", "Current", "A")}
        first, u1, second, u2 = units[mode]
        a = st.number_input(f"{first} ({u1})", min_value=0.0, value=2.0, key="ohm_a")
        b = st.number_input(f"{second} ({u2})", min_value=0.0, value=5.0, key="ohm_b")
        if st.button("Calculate", key="ohm_calc"):
            if mode == "Voltage (V)": result = Q_(a, "A") * Q_(b, "ohm")
            elif mode == "Current (I)":
                if b == 0: st.error("Resistance must be greater than zero."); st.stop()
                result = Q_(a, "V") / Q_(b, "ohm")
            else:
                if b == 0: st.error("Current must be greater than zero."); st.stop()
                result = Q_(a, "V") / Q_(b, "A")
            show_result(mode, "V = I × R", result, "Ohm's law relates voltage, current and resistance for an ohmic element under the applicable operating conditions.")
    elif calculator == "DC electrical power":
        st.subheader("DC electrical power")
        st.latex(r"P = V I")
        voltage = st.number_input("Voltage (V)", min_value=0.0, value=24.0, key="dc_v")
        current = st.number_input("Current (A)", min_value=0.0, value=5.0, key="dc_i")
        if st.button("Calculate", key="dc_calc"):
            result = Q_(voltage, "V") * Q_(current, "A")
            show_result("DC power", "P = V × I", result.to("W"), "For a DC circuit, electrical power is the product of voltage across the load and current through it.")
    elif calculator == "Three-phase electrical power":
        st.subheader("Three-phase real power")
        st.latex(r"P = \\sqrt{3} V_L I_L \\cos\\phi")
        voltage = st.number_input("Line-to-line voltage (V)", min_value=0.0, value=400.0, key="3ph_v")
        current = st.number_input("Line current (A)", min_value=0.0, value=10.0, key="3ph_i")
        pf = st.number_input("Power factor (0 to 1)", min_value=0.0, max_value=1.0, value=0.9, key="3ph_pf")
        if st.button("Calculate", key="3ph_calc"):
            result = math.sqrt(3) * Q_(voltage, "V") * Q_(current, "A") * pf
            show_result("Three-phase real power", "P = √3 × V_L × I_L × power factor", result.to("kW"), "Uses balanced three-phase conditions and line-to-line voltage with line current.", "Assumes a balanced sinusoidal system. For distorted waveforms or unbalanced loads, use an appropriate power calculation.")
    elif calculator == "Rectangle area":
        st.subheader("Rectangle area")
        st.latex(r"A = L W")
        length = st.number_input("Length (m)", min_value=0.0, value=10.0, key="rect_l")
        width = st.number_input("Width (m)", min_value=0.0, value=5.0, key="rect_w")
        if st.button("Calculate", key="rect_calc"):
            result = Q_(length, "m") * Q_(width, "m")
            show_result("Rectangle area", "A = L × W", result.to("m^2"), "Area is calculated by multiplying the perpendicular length and width.")
    elif calculator == "Normal stress":
        st.subheader("Average normal stress")
        st.latex(r"\\sigma = \\frac{F}{A}")
        force = st.number_input("Axial force (N)", min_value=0.0, value=10000.0, key="stress_f")
        area = st.number_input("Cross-sectional area (mm²)", min_value=0.0, value=100.0, key="stress_a")
        if st.button("Calculate", key="stress_calc"):
            if area <= 0: st.error("Area must be greater than zero.")
            else:
                result = Q_(force, "N") / Q_(area, "mm^2")
                show_result("Average normal stress", "σ = F / A", result.to("MPa"), "Average axial stress is the applied axial force divided by the resisting cross-sectional area.", "This is an average-stress calculation; it does not check buckling, stress concentrations, fatigue, material capacity or design-code requirements.")
    elif calculator == "Fluid volumetric flow rate":
        st.subheader("Volumetric flow rate")
        st.latex(r"Q = A v")
        area = st.number_input("Flow area (m²)", min_value=0.0, value=0.05, key="flow_a")
        velocity = st.number_input("Average flow velocity (m/s)", min_value=0.0, value=2.0, key="flow_v")
        if st.button("Calculate", key="flow_calc"):
            result = Q_(area, "m^2") * Q_(velocity, "m/s")
            show_result("Volumetric flow rate", "Q = A × v", result.to("L/s"), "Volumetric flow rate equals the cross-sectional flow area multiplied by average velocity.", "Assumes the supplied velocity represents the cross-sectional average and the flow is appropriately described by this one-dimensional relation.")
    elif calculator == "Mass density":
        st.subheader("Mass density")
        st.latex(r"\\rho = \\frac{m}{V}")
        mass = st.number_input("Mass (kg)", min_value=0.0, value=100.0, key="density_m")
        volume = st.number_input("Volume (m³)", min_value=0.0, value=0.05, key="density_v")
        if st.button("Calculate", key="density_calc"):
            if volume <= 0: st.error("Volume must be greater than zero.")
            else:
                result = Q_(mass, "kg") / Q_(volume, "m^3")
                show_result("Mass density", "ρ = m / V", result.to("kg/m^3"), "Density is mass divided by the volume occupied.")
    elif calculator == "Kinetic energy":
        st.subheader("Translational kinetic energy")
        st.latex(r"E_k = \\frac{1}{2} m v^2")
        mass = st.number_input("Mass (kg)", min_value=0.0, value=10.0, key="kin_m")
        velocity = st.number_input("Speed (m/s)", min_value=0.0, value=3.0, key="kin_v")
        if st.button("Calculate", key="kin_calc"):
            result = 0.5 * Q_(mass, "kg") * Q_(velocity, "m/s") ** 2
            show_result("Kinetic energy", "Eₖ = ½ m v²", result.to("J"), "Translational kinetic energy depends on mass and the square of speed.")

# ----------------------------- Dimensional Checker -----------------------------
elif page == "Dimensional Checker":
    st.title("Dimensional Compatibility Checker")
    st.write("Check whether two units have compatible physical dimensions, or inspect the dimensionality of a unit.")
    mode = st.radio("Check type", ["Compare two units", "Inspect one unit"], horizontal=True)
    if mode == "Compare two units":
        c1, c2 = st.columns(2)
        with c1:
            unit_a = st.text_input("First unit", value="newton")
        with c2:
            unit_b = st.text_input("Second unit", value="kg*m/s^2")
        if st.button("Check compatibility", type="primary", key="dim_compare"):
            try:
                ua, ub = ureg.parse_units(unit_a.strip()), ureg.parse_units(unit_b.strip())
                da, db = ua.dimensionality, ub.dimensionality
                st.write(f"First dimensionality: `{da}`")
                st.write(f"Second dimensionality: `{db}`")
                if da == db:
                    st.success("Dimensionally compatible. A value expressed in the first unit can be converted to the second unit.")
                    try:
                        st.write(f"Conversion factor: 1 {ua:~} = {Q_(1, ua).to(ub).magnitude:.10g} {ub:~}")
                    except Exception:
                        st.caption("The units are dimensionally compatible, but a direct conversion may require additional context.")
                else:
                    st.error("Dimensionally incompatible. These units cannot be directly converted.")
            except Exception as exc:
                st.error(f"Invalid unit expression: {exc}")
    else:
        unit = st.text_input("Unit expression", value="kg*m/s^2")
        if st.button("Inspect dimensions", type="primary", key="dim_inspect"):
            try:
                parsed_unit = ureg.parse_units(unit.strip())
                st.success(f"Unit: {parsed_unit:~}")
                st.write(f"Dimensionality: `{parsed_unit.dimensionality}`")
                st.write(f"SI base-unit representation: `{Q_(1, parsed_unit).to_base_units():~.8g}`")
            except Exception as exc:
                st.error(f"Invalid unit expression: {exc}")

# ----------------------------- Exam Mock Tests -----------------------------
elif page == "Exam Mock Tests":
    render_exam_page()

# ----------------------------- About -----------------------------
elif page == "About & Disclaimer":
    st.title("About Engineering & Science Toolkit")
    st.write(
        "Engineering & Science Toolkit is an educational reference application for "
        "scientific and engineering quantities, formula relationships, SI units and unit conversions."
    )
    st.subheader("What is included?")
    st.markdown(
        "- Searchable library of 500 quantity records.\n"
        "- 20 science and engineering disciplines.\n"
        "- Individual quantity reference pages.\n"
        "- Unit conversion using the Pint Python library.\n"
        "- Original GRE, LSAT, SAT, ACT and GMAT practice question sets."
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
  <strong>ENGINEERING &amp; SCIENCE TOOLKIT</strong><br>
  Independent educational reference platform. Verify all technical information before professional use.<br><br>
  Design adapted from <a href="https://html5up.net/editorial" target="_blank" rel="noopener">Editorial by HTML5 UP</a> · Licensed under <a href="https://html5up.net/license" target="_blank" rel="noopener">CCA 3.0</a>.<br>
  © Engineering &amp; Science Toolkit. All rights reserved for original content.
</div>
""", unsafe_allow_html=True)
