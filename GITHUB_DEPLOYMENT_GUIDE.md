# GitHub deployment checklist

1. Download and extract the project ZIP.
2. Open the existing GitHub repository.
3. Use **Add file → Upload files**.
4. Upload the contents of the `engineering_science_toolkit` folder to the repository root (not the enclosing folder).
5. Replace existing `app.py`, `exam_module.py`, `README.md` and content files when prompted.
6. Ensure `.streamlit/config.toml` is included. If GitHub's upload interface hides dotfolders, create `.streamlit` and add `config.toml` separately.
7. Commit the changes.
8. In Streamlit Community Cloud, confirm the main file path is `app.py`.
9. Wait for the app to redeploy, then test every navigation item, calculators, formula links, article links and exam submission.

Keep `requirements.txt` as supplied. No new Python package is required for the Editorial redesign.


## Configure user accounts
After deploying the updated code, follow `ACCOUNT_SETUP_GUIDE.md`: create a Supabase project, run `supabase_setup.sql`, enable email authentication, and add `[supabase]` URL and anon key to Streamlit Community Cloud Secrets. Never commit the service-role key or `secrets.toml`.
