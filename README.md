# Engineering & Science Toolkit

A Streamlit reference and practice application for engineering and science learners.

## Included sections
- Searchable formula and physical-quantity library
- 20 engineering and science disciplines
- Unit converter with dimensional compatibility checks
- Unit-aware formula calculator
- Engineering calculators
- Dimensional checker
- Educational articles with worked examples and related references
- Original short practice banks for GRE, LSAT, SAT, ACT and GMAT

## Design
The interface has been restyled using the visual direction of the supplied 8B Evenkeel template: white paper, black typography, a restrained red accent, Host Grotesk, oversized headings, hairline rules and ledger-like rows. See `TEMPLATE_ADAPTATION.md` for the adaptation notes.

## Deploy on Streamlit Community Cloud
1. Download and extract this ZIP.
2. Upload the contents of the `engineering_science_toolkit` folder to the root of your existing GitHub repository. The `app.py` file should be at the repository root.
3. Ensure the `.streamlit/config.toml` folder is uploaded (GitHub may hide dot-folders in some file pickers; use Add file > Upload files or create the folder through GitHub if needed).
4. Keep the complete `database/`, `content/` and `seo/` folders.
5. Keep `requirements.txt` at the repository root.
6. Commit the changes. Streamlit Community Cloud should redeploy automatically.

## Requirements
- Python 3.10+
- Streamlit 1.40+
- Pint 0.24+
- Pandas 2.2+

## Technical disclaimer
This is an educational reference application. Formula relationships and examples may be simplified, context-dependent or unverified. Check assumptions, units, applicable standards and authoritative references before using outputs in engineering design or safety-critical work.

Exam content consists of original practice questions. These short question banks are not official exam material, full-length simulations, adaptive tests or official score predictors.
