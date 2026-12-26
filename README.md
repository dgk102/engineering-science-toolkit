# Engineering & Science Toolkit — Streamlit

A Streamlit application for browsing scientific and engineering quantities, formula relationships, SI units and unit conversions.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Upload the project files to your GitHub repository.
2. In Streamlit Community Cloud, connect the repository.
3. Set the main file path to `app.py`.
4. Deploy. Streamlit will install packages from `requirements.txt`.

## Project structure

```text
engineering_science_toolkit/
├── app.py
├── requirements.txt
└── database/
    └── quantities.json
```

## Included in this version

- Home page and navigation
- Searchable formula library
- 20 discipline categories
- Individual quantity detail pages (opened from quantity links)
- Responsive layout styling
- Unit converter
- About and engineering disclaimer

## Important technical note

This is an educational reference application. The quantity database contains formula relationships and notes that have not all been independently validated. Some may be simplified, empirical, context-dependent or incomplete. Verify equations, assumptions, units and applicable standards against authoritative references before professional use.
