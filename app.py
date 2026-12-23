import json
from pathlib import Path

import pandas as pd
import streamlit as st
import pint

st.set_page_config(
    page_title="Engineering & Science Toolkit",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

ureg = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
Q_ = ureg.Quantity

DATA_FILE = Path(__file__).parent / "database" / "quantities.json"

@st.cache_data
def load_quantities():
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return pd.DataFrame(json.load(f))

df = load_quantities()

st.title("📐 Engineering & Science Toolkit")
st.caption("A searchable reference for scientific formulas, physical quantities and unit conversions.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Choose a tool", ["Home", "Formula Library", "Unit Converter", "About"])
    st.divider()
    st.caption(f"{df['field'].nunique()} disciplines · {len(df)} quantity entries")

if page == "Home":
    st.subheader("Explore the toolkit")
    c1, c2, c3 = st.columns(3)
    c1.metric("Disciplines", f"{df['field'].nunique()}")
    c2.metric("Quantity entries", f"{len(df)}")
    c3.metric("Tools", "2")
    st.markdown("### Browse by discipline")
    cols = st.columns(2)
    for i, field in enumerate(sorted(df["field"].unique())):
        with cols[i % 2]:
            count = len(df[df["field"] == field])
            st.write(f"**{field}** — {count} quantities")
    st.info("Choose Formula Library to search formulas, or Unit Converter to convert compatible units.")

elif page == "Formula Library":
    st.subheader("Formula Library")
    left, right = st.columns([1, 2])
    with left:
        selected_field = st.selectbox("Discipline", ["All disciplines"] + sorted(df["field"].unique()))
    with right:
        search = st.text_input("Search quantity or symbol", placeholder="e.g. voltage, Reynolds number, stress")
    filtered = df.copy()
    if selected_field != "All disciplines":
        filtered = filtered[filtered["field"] == selected_field]
    if search.strip():
        term = search.strip().lower()
        mask = (
            filtered["name"].str.lower().str.contains(term, na=False)
            | filtered["symbol"].str.lower().str.contains(term, na=False)
            | filtered["formula"].str.lower().str.contains(term, na=False)
        )
        filtered = filtered[mask]
    st.caption(f"{len(filtered)} matching entries")
    if filtered.empty:
        st.warning("No matching quantity found. Try another search term.")
    else:
        for _, item in filtered.iterrows():
            with st.expander(f"{item['name']}  |  {item['field']}"):
                a, b, c = st.columns(3)
                a.write("**Symbol**")
                a.write(item["symbol"])
                b.write("**SI unit**")
                b.write(item["si_unit"])
                c.write("**Dimension**")
                c.write(item["dimension"])
                st.markdown("**Formula / relationship**")
                st.latex(item["formula"].replace("×", r"\times").replace("Δ", r"\Delta").replace("ρ", r"\rho").replace("π", r"\pi").replace("θ", r"\theta").replace("μ", r"\mu").replace("ν", r"\nu").replace("λ", r"\lambda").replace("ω", r"\omega").replace("σ", r"\sigma").replace("ε", r"\epsilon").replace("ṁ", r"\dot m").replace("²", "^2").replace("³", "^3").replace("₀", "_0").replace("₁", "_1").replace("₂", "_2").replace("ₑ", "_e").replace("ᵣₑᵥ", r"_{rev}").replace("⁺", "^+").replace("√", r"\sqrt{}"))
                st.write(item["notes"])

elif page == "Unit Converter":
    st.subheader("Unit Converter")
    st.write("Enter a value, choose the source and target units, and convert.")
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
        "meter**2", "hectare", "acre", "meter**3/second",
        "newton*meter", "kilogram/meter**3", "pascal*second", "meter**2/second",
        "radian", "degree"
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
    st.caption("Note: angle, temperature, logarithmic and context-dependent units require care. This converter checks dimensional compatibility.")

elif page == "About":
    st.subheader("About this project")
    st.write(
        "Engineering & Science Toolkit is an educational reference application for "
        "physical quantities, equations, SI units and unit conversions."
    )
    st.warning(
        "Important: This is an early testing version. Formula relationships are simplified "
        "and some quantities are context-dependent. Verify engineering calculations against "
        "the relevant textbooks, standards, design codes and project requirements before use."
    )
    st.write("Conversion calculations are handled by the Pint Python library.")
