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
    page_title="Engineering & Science Toolkit | Formulas, Calculators & Guides",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="collapsed",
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

# ----------------------------- Styling -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Host+Grotesk:wght@300;400;500;600;700&display=swap');
:root {
  --ink:#0b0b0b; --muted:#6b6b6b; --red:#d12a1e; --paper:#ffffff;
  --soft:#f2f2f2; --line:#dadada;
}
html, body, [class*="css"], [data-testid="stAppViewContainer"] {font-family:'Host Grotesk',Arial,sans-serif; color:var(--ink);}
[data-testid="stAppViewContainer"] {background:var(--paper);}
[data-testid="stHeader"] {background:rgba(255,255,255,.94);}
[data-testid="stSidebar"] {display:none;}
.main .block-container {max-width:1600px; padding:1.5rem clamp(1rem,4vw,3.5rem) 5rem;}
#MainMenu, footer {visibility:hidden;}
.brandbar {display:flex; align-items:center; justify-content:space-between; gap:1rem; border-bottom:1px solid var(--line); padding:0 0 1rem; margin:0 0 1.5rem;}
.brandmark {font-size:1.05rem; font-weight:700; letter-spacing:-.04em; display:flex; align-items:center; gap:.55rem;}
.branddot {width:10px;height:10px;border-radius:50%;background:var(--red);display:inline-block;}
.brandmeta {font-size:.72rem;color:var(--muted);text-align:right;}
.nav-label {font-size:.68rem;letter-spacing:.02em;color:var(--muted);margin:.25rem 0 .35rem;}
div[data-testid="stRadio"] > label {display:none;}
div[data-testid="stRadio"] div[role="radiogroup"] {display:flex; flex-wrap:wrap; gap:.15rem .3rem; border-bottom:1px solid var(--line); padding:0 0 .8rem; margin-bottom:2.6rem;}
div[data-testid="stRadio"] label[data-baseweb="radio"] {padding:.35rem .7rem; margin:0; border-radius:999px; border:1px solid transparent; font-size:.82rem; color:var(--muted);}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {background:var(--ink); color:white; border-color:var(--ink);}
div[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {display:none;}
h1 {font-size:clamp(2.8rem,7.8vw,7.5rem)!important; line-height:.91!important; letter-spacing:-.065em!important; font-weight:500!important; color:var(--ink)!important; margin:0 0 1.2rem!important;}
h2 {font-size:clamp(1.8rem,4vw,3.5rem)!important; line-height:.98!important; letter-spacing:-.055em!important; font-weight:500!important; color:var(--ink)!important;}
h3 {font-size:1.45rem!important; letter-spacing:-.035em!important; font-weight:500!important; color:var(--ink)!important;}
p, li, label, .stMarkdown {font-size:.96rem; line-height:1.55;}
.eyebrow {font-size:.72rem; color:var(--red); font-weight:700; margin-bottom:.8rem;}
.lead {font-size:clamp(1.05rem,1.8vw,1.4rem); line-height:1.4; color:#444; max-width:760px;}
.hero-template {position:relative; padding:clamp(2rem,7vw,6.5rem) 0 clamp(3rem,8vw,7rem); border-bottom:1px solid var(--line); margin-bottom:3.5rem;}
.hero-template:before {content:'';position:absolute;top:0;bottom:0;left:37%;width:1px;background:var(--line);pointer-events:none;}
.hero-template h1 {max-width:1050px; position:relative;}
.hero-template .lead {margin-left:37.5%; max-width:600px;}
.hero-foot {display:flex;align-items:center;justify-content:space-between;gap:1rem;margin-top:2.5rem;}
.rule-heading {border-top:1px solid var(--line); padding-top:1rem; margin:3rem 0 1.2rem;}
.rule-heading small {color:var(--red);font-size:.7rem;font-weight:700;}
.rule-row {display:grid;grid-template-columns:minmax(180px,1fr) 2fr;gap:2rem;padding:1.2rem 0;border-bottom:1px solid var(--line);}
.rule-row strong {font-size:1.05rem;font-weight:600;}
.small-muted, .stCaption, [data-testid="stCaptionContainer"] {color:var(--muted)!important;font-size:.82rem!important;}
.discipline-card {padding:1.1rem 0;border-top:1px solid var(--line);min-height:125px;margin-bottom:.8rem;border-radius:0;}
div[data-testid="stMetric"] {background:transparent;padding:.5rem 0 1rem;border-radius:0;border-bottom:1px solid var(--line);}
div[data-testid="stMetricLabel"] {color:var(--muted)!important;font-size:.75rem!important;}
div[data-testid="stMetricValue"] {font-size:2rem!important;letter-spacing:-.05em;font-weight:500!important;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:0!important;border-color:var(--line)!important;}
.stButton > button, div[data-testid="stFormSubmitButton"] button {border-radius:999px;background:var(--ink);color:white;border:1px solid var(--ink);padding:.65rem 1.35rem;font-weight:600;min-height:44px;transition:background .2s,border-color .2s;}
.stButton > button:hover, div[data-testid="stFormSubmitButton"] button:hover {background:var(--red);border-color:var(--red);color:white;}
.stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {border-radius:0!important;border:0!important;border-bottom:1px solid var(--ink)!important;background:transparent!important;}
[data-testid="stAlert"] {border-radius:0!important;}
hr {border-color:var(--line)!important;}
a {color:var(--ink)!important;text-decoration-thickness:1px;text-underline-offset:4px;}
a:hover {color:var(--red)!important;}
@media(max-width:760px){
 .main .block-container {padding-left:1rem;padding-right:1rem;}
 .brandbar {align-items:flex-start;}
 .brandmeta {max-width:45%;}
 .hero-template:before {left:12px;opacity:.5;}
 .hero-template .lead {margin-left:1.3rem;}
 .hero-foot {align-items:flex-start;flex-direction:column;}
 .rule-row {grid-template-columns:1fr;gap:.35rem;}
 div[data-testid="stRadio"] div[role="radiogroup"] {gap:.25rem;}
}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;}}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="brandbar">
  <div class="brandmark"><span class="branddot"></span> Engineering &amp; Science Toolkit</div>
  <div class="brandmeta">A practical reference for engineering, science<br>and technical learning</div>
</div>
""", unsafe_allow_html=True)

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
        st.markdown("<div class='eyebrow'>ENGINEERING &amp; SCIENCE TOOLKIT</div>", unsafe_allow_html=True)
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
        st.markdown("<div class='eyebrow'>ENGINEERING &amp; SCIENCE TOOLKIT</div>", unsafe_allow_html=True)
        if st.button("← Back to Formula Library"):
            st.query_params.clear()
            st.rerun()
        render_quantity(match.iloc[0].to_dict())
    st.stop()

# ----------------------------- Navigation -----------------------------
page_options = ["Home", "Formula Library", "Disciplines", "Educational Articles", "Unit Converter", "Formula Calculator", "Engineering Calculators", "Dimensional Checker", "Exam Mock Tests", "About & Disclaimer"]
st.markdown("<div class='nav-label'>EXPLORE THE TOOLKIT</div>", unsafe_allow_html=True)
page = st.radio("Navigation", page_options, horizontal=True, label_visibility="collapsed", key="main_navigation")

# ----------------------------- Home -----------------------------
if page == "Home":
    st.markdown(
        f"""<section class="hero-template">
        <div class="eyebrow">REFERENCE · CALCULATE · UNDERSTAND</div>
        <h1>Engineering<br>&amp; science,<br>made usable.</h1>
        <p class="lead">A working toolkit for technical study and engineering practice. Search quantities, check units, explore equations and work through original exam practice.</p>
        <div class="hero-foot"><span class="small-muted">20 disciplines · {len(df):,} quantity references · 5 exam practice banks</span><span class="small-muted">Built for curious minds and careful calculations.</span></div>
        </section>""",
        unsafe_allow_html=True,
    )
    st.markdown("<div class='eyebrow'>START WITH A QUESTION</div>", unsafe_allow_html=True)
    st.header("Find a quantity or relationship.")
    home_search = st.text_input(
        "Search the formula library",
        placeholder="Search voltage, pressure, Reynolds number, W, Pa…",
        label_visibility="collapsed",
    )
    if home_search.strip():
        term = home_search.strip().lower()
        searchable = df[["name", "symbol", "si_unit", "dimension", "formula", "notes", "field"]].astype(str)
        mask = searchable.apply(lambda col: col.str.contains(re.escape(term), case=False, na=False)).any(axis=1)
        results = df[mask].head(12)
        if results.empty:
            st.info("No matching quantities found. Try another search term.")
        else:
            for _, item in results.iterrows():
                st.markdown(f"<div class='rule-row'><strong><a href='?quantity={quote(item['slug'])}'>{item['name']}</a></strong><span class='small-muted'>{item['field']} · {item['symbol']} · {item['si_unit']}</span></div>", unsafe_allow_html=True)

    st.markdown("<div class='rule-heading'><small>THE TOOLKIT</small></div>", unsafe_allow_html=True)
    st.header("A reference library. Practical tools. Clear explanations.")
    metrics = st.columns(3)
    metrics[0].metric("Disciplines", f"{len(disciplines)}")
    metrics[1].metric("Quantity references", f"{len(df):,}")
    metrics[2].metric("Exam practice tracks", "5")

    st.markdown("<div class='rule-heading'><small>01 / BROWSE</small></div>", unsafe_allow_html=True)
    st.header("Twenty fields of study.")
    cols = st.columns(2)
    for i, field in enumerate(disciplines):
        count = int((df["field"] == field).sum())
        with cols[i % 2]:
            st.markdown(
                f"""<div class="discipline-card"><div class="eyebrow">{i+1:02d} / DISCIPLINE</div>
                <strong>{field}</strong><br><span class="small-muted">{count} quantity references</span><br>
                <span class="small-muted">{DISCIPLINE_DESCRIPTIONS.get(field, '')}</span></div>""",
                unsafe_allow_html=True,
            )

    st.markdown("<div class='rule-heading'><small>02 / LEARN</small></div>", unsafe_allow_html=True)
    st.header("Guides with worked examples.")
    for article in articles[:4]:
        st.markdown(f"<div class='rule-row'><strong><a href='?article={quote(article['slug'])}'>{article['title']}</a></strong><span>{article['description']}<br><span class='small-muted'>{article['category']} · {article['read_time']} read</span></span></div>", unsafe_allow_html=True)
    st.caption("Use Educational Articles in the navigation above to browse all guides.")

    st.markdown("<div class='rule-heading'><small>03 / WORK</small></div>", unsafe_allow_html=True)
    st.header("Tools for the next calculation.")
    tool_rows = [
        ("Unit converter", "Convert compatible units and check dimensional consistency."),
        ("Formula calculator", "Evaluate expressions with unit-aware variables."),
        ("Engineering calculators", "Solve selected electrical, mechanical and fluid calculations."),
        ("Dimensional checker", "Test whether an equation is dimensionally consistent."),
        ("Exam mock tests", "Practice original questions for GRE, LSAT, SAT, ACT and GMAT."),
    ]
    for i, (name, desc) in enumerate(tool_rows, 1):
        st.markdown(f"<div class='rule-row'><strong>{i:02d} &nbsp; {name}</strong><span>{desc}</span></div>", unsafe_allow_html=True)
    st.caption("Engineering and scientific references are educational aids. Verify equations, assumptions, units and applicable standards before relying on results in professional work.")

# ----------------------------- Formula Library -----------------------------
elif page == "Formula Library":
    st.title("Formula library")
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
    st.title("Educational articles")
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
