# Engineering & Science Toolkit — Streamlit

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload the project files to your GitHub repository.
2. In Streamlit Community Cloud, connect the repository.
3. Set the main file path to `app.py`.
4. Deploy. Streamlit installs dependencies from `requirements.txt`.

## Project structure
```text
engineering_science_toolkit/
├── app.py
├── requirements.txt
└── database/
    └── quantities.json
```

## Features
- Home page and navigation
- Searchable library with 20 disciplines and 500 quantity records
- Individual quantity reference pages
- Unit converter with dimensional compatibility checks
- Formula calculator for unit-aware expressions
- Engineering calculators: Ohm's law, DC power, balanced three-phase real power, rectangle area, average normal stress, volumetric flow, density and kinetic energy
- Dimensional checker for comparing or inspecting units
- Input validation, calculation explanations and engineering disclaimers

## Engineering limitations
This is an educational and preliminary reference application. Formula database relationships have not all been independently validated. The engineering calculators implement simplified relationships and do not replace detailed design calculations, safety reviews, manufacturer data, or applicable standards. Verify equations, assumptions, units, boundary conditions and design-code requirements before professional use.


## Phase 3 — Content and SEO
- Eight educational articles with worked examples and related quantity links.
- SEO preparation files in `seo/`: sitemap.xml, robots.txt and Google Search Console instructions.
- Streamlit limitation: these SEO files are not served at the domain root automatically, and individual page title/meta description tags are not reliably configurable from the app. Complete Search Console verification and publish sitemap/robots after domain/hosting setup.
