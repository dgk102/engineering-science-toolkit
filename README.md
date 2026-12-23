# Engineering & Science Toolkit

A Streamlit application for browsing scientific and engineering quantities, formulas, SI units and unit conversions.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Deploy this GitHub repository using Streamlit Community Cloud. Set the main file path to `app.py`.

## Data
The quantity catalogue is stored in `database/quantities.json`. Each record includes discipline, quantity, symbol, SI unit, dimensional representation, formula/relationship and notes.

## Important
This is an educational MVP. Validate formulas, assumptions, units and engineering calculations against authoritative references and applicable standards before professional use.
