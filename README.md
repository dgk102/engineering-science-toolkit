# QUANTEST — Engineering, Science & Test Preparation

A Streamlit educational platform with an Editorial-inspired interface.

## Features
- Home page with exam discovery tiles and QUANTEST branding.
- Formula library with 500 quantity records across 20 disciplines.
- Educational articles and worked examples.
- Unified Calculator page with searchable unit selectors and a 500-record formula selector.
- Account registration with personal profile fields and optional profile picture.
- Account-only exam practice and private test history dashboard.
- Separate question-bank JSON file for each supported exam and each listed university.

## Supported examinations
GMAT, GRE, IELTS, PTE, Duolingo English Test, CSS, NTS, and University Entrance Exams (NUST, NED, UET Lahore, GIKI, PIEAS, FAST-NUCES, COMSATS and Other University).

The GMAT and GRE starter banks contain original multiple-choice practice questions. Other question-bank files are intentionally empty and ready for your future content. IELTS/PTE/Duolingo writing and speaking formats require constructed-response workflows before they can be automatically scored.

## Run/deploy
- Main file: `app.py`
- Python dependencies: `requirements.txt`
- Streamlit Community Cloud is supported.
- Follow `ACCOUNT_SETUP_GUIDE.md` and run `supabase_setup.sql` to enable accounts, profile storage and private test history.
- See `content/exams/QUESTION_BANK_GUIDE.md` to add questions without mixing exams.

## Content files
- `database/quantities.json`: 500 formula/quantity reference records.
- `content/articles.json`: educational articles.
- `content/exams/*.json`: separate exam question banks.
- `content/exams/university_entrance/*.json`: separate university question banks.

## Disclaimer
This is an independent educational resource and is not affiliated with the examination owners or universities. Formula references may be simplified or context-dependent. Verify technical information before professional use.

Design adapted from Editorial by HTML5 UP: https://html5up.net/editorial (CCA 3.0 license; see `HTML5UP_LICENSE.txt` and `TEMPLATE_ATTRIBUTION.md`).
