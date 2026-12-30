# Engineering & Science Toolkit — Editorial Edition

A Streamlit-based engineering and science reference platform with a minimalist editorial interface adapted from **Editorial by HTML5 UP**.

## Included sections
- Editorial-style homepage and navigation
- Searchable formula and quantity library (20 disciplines; source database contains 500 records)
- Individual quantity reference pages
- Discipline directory
- Educational articles and worked examples
- Unit converter with dimensional compatibility checks
- Unit-aware formula calculator
- Engineering calculators: Ohm's law, DC power, three-phase power, rectangle area, normal stress, flow rate, density and kinetic energy
- Dimensional compatibility checker
- Exam practice for GRE, LSAT, SAT, ACT and GMAT (100 original starter questions)
- About and engineering disclaimer

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Upload the **contents** of this folder to the root of your GitHub repository.
2. Connect the repository to Streamlit Community Cloud.
3. Set the main file path to `app.py`.
4. Deploy.

## Project structure
```text
engineering_science_toolkit/
├── app.py
├── exam_module.py
├── requirements.txt
├── .streamlit/config.toml
├── database/quantities.json
├── content/articles.json
├── content/exams/question_bank.json
├── content/exams/EXAM_FORMAT_NOTES.md
├── seo/
└── HTML5UP_LICENSE.txt
```

## Design and attribution
The interface is an adaptation of **Editorial by HTML5 UP** (https://html5up.net/editorial). The template is licensed under Creative Commons Attribution 3.0. The original license text is included in `HTML5UP_LICENSE.txt`, and attribution is provided in the application footer. The Streamlit interface recreates the template's editorial layout and styling; it does not run the template's original JavaScript navigation.

## Exam practice limitations
Question banks contain original educational practice questions. Each exam currently has 20 starter questions, so timed tests are short sample simulations rather than full-length official mock exams. Scores are raw practice scores, not official or predictive scaled scores. Exam names are trademarks of their respective owners; this application is not affiliated with ETS, LSAC, College Board, ACT or GMAC.

## SEO notes
The app uses descriptive page headings, introductory copy and internal links. Streamlit Community Cloud has limitations around per-page HTML metadata and serving custom root-level `sitemap.xml` and `robots.txt` files. The files in `seo/` are preparation assets and are not automatically served at the domain root. Do not submit a sitemap URL until the deployment actually serves it.

## Engineering disclaimer
This is an educational and preliminary reference application. Formula database relationships have not all been independently validated. Calculators use simplified relationships and do not replace detailed design calculations, safety reviews, manufacturer data or applicable standards. Verify equations, assumptions, units, boundary conditions and design-code requirements before professional use.
