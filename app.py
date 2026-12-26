import json
import re
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import pint
import streamlit as st

st.set_page_config(
    page_title="Engineering & Science Toolkit",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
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

# ----------------------------- Styling -----------------------------
st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px;}
    .hero {
        padding: 2rem 2.2rem; border-radius: 18px;
        background: linear-gradient(120deg, #10243a 0%, #164e63 100%);
        color: white; margin-bottom: 1.5rem;
    }
    .hero h1 {color: white; margin-bottom: .45rem; font-size: clamp(2rem, 4vw, 3rem);}
    .hero p {color: #e3edf4; font-size: 1.08rem; margin-bottom: 0;}
    .small-muted {color: #64748b; font-size: .9rem;}
    .discipline-card {
        padding: 1rem 1.1rem; border: 1px solid rgba(128,128,128,.25);
        border-radius: 12px; min-height: 112px; margin-bottom: .7rem;
    }
    .quantity-symbol {font-size: 1.1rem; font-weight: 650;}
    div[data-testid="stMetric"] {
        background: rgba(128,128,128,.07); padding: 1rem; border-radius: 12px;
    }
    @media (max-width: 640px) {
        .block-container {padding-left: 1rem; padding-right: 1rem;}
        .hero {padding: 1.35rem;}
    }
</style>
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

# ----------------------------- Navigation -----------------------------
with st.sidebar:
    st.markdown("## 📐 Toolkit")
    st.caption("Engineering & Science Toolkit")
    page = st.radio(
        "Navigation",
        ["Home", "Formula Library", "Disciplines", "Unit Converter", "About & Disclaimer"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"{len(disciplines)} disciplines")
    st.caption(f"{len(df):,} quantity entries")
    st.caption("Educational reference application")

# ----------------------------- Home -----------------------------
if page == "Home":
    st.markdown(
        f"""<div class="hero">
        <h1>Engineering &amp; Science Toolkit</h1>
        <p>Explore physical quantities, formula relationships, SI units and practical unit conversions.</p>
        </div>""",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Disciplines", f"{len(disciplines)}")
    c2.metric("Quantity references", f"{len(df):,}")
    c3.metric("Available tools", "2")
    st.subheader("Find a quantity")
    home_search = st.text_input(
        "Search the formula library",
        placeholder="Try voltage, pressure, Reynolds number, W, Pa...",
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
                st.markdown(
                    f"- **[{item['name']}](?quantity={quote(item['slug'])})** "
                    f"· {item['field']} · {item['symbol']} · {item['si_unit']}"
                )
    st.subheader("Browse disciplines")
    cols = st.columns(2)
    for i, field in enumerate(disciplines):
        count = int((df["field"] == field).sum())
        with cols[i % 2]:
            st.markdown(
                f"""<div class="discipline-card">
                <strong>{field}</strong><br>
                <span class="small-muted">{count} quantity references</span><br>
                <span class="small-muted">{DISCIPLINE_DESCRIPTIONS.get(field, '')}</span>
                </div>""",
                unsafe_allow_html=True,
            )
    st.info("Use the Formula Library to search and open individual quantity reference pages.")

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

# ----------------------------- Unit Converter -----------------------------
elif page == "Unit Converter":
    st.title("Unit Converter")
    st.write("Enter a value, choose compatible source and target units, and convert.")
    value = st.number_input("Value", value=1.0, format="%.8g")
    common_units = [
        "meter", "kilometer", "centimeter", "millimeter", "mile", "foot", "inch",
        "kilogram", "gram", "milligram", "tonne", "pound",
        "second", "minute", "hour", "day",
        "meter/second", "kilometer/hour", "mile/hour",
        "newton", "kilonewton", "pound_force",
        "pascal", "kilopascal", "megapascal", "bar", "psi",
        "joule", "kilojoule", "calorie", "kilowatt_hour",
        "watt", "kilowatt", "megawatt", "horsepower",
        "ampere", "milliampere", "volt", "millivolt", "ohm", "kilohm",
        "farad", "microfarad", "nanofarad", "henry", "millihenry",
        "hertz", "kilohertz", "megahertz", "gigahertz",
        "liter", "milliliter", "meter**3", "liter/second", "meter**3/second",
        "degree_Celsius", "kelvin", "degree_Fahrenheit",
        "meter**2", "hectare", "acre", "newton*meter",
        "kilogram/meter**3", "pascal*second", "meter**2/second",
        "radian", "degree",
    ]
    c1, c2 = st.columns(2)
    with c1:
        from_unit = st.selectbox("From unit", common_units, index=0)
    with c2:
        to_unit = st.selectbox("To unit", common_units, index=1)
    if st.button("Convert", type="primary"):
        try:
            quantity = Q_(value, from_unit)
            converted = quantity.to(to_unit)
            st.success(f"{value:g} {from_unit} = {converted.magnitude:.10g} {to_unit}")
        except pint.errors.DimensionalityError:
            st.error("These units measure different dimensions and cannot be converted.")
        except Exception as exc:
            st.error(f"Conversion error: {exc}")
    st.caption("Angle, temperature, logarithmic and context-dependent units require care. Dimensional compatibility alone does not establish engineering suitability.")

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
        "- Unit conversion using the Pint Python library."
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
