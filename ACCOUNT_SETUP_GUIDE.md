# QUANTEST account setup

1. Create a Supabase project at https://supabase.com/.
2. In Supabase Dashboard, open SQL Editor and run the complete updated `supabase_setup.sql` file. If you previously configured accounts, run this updated SQL again so the profile table, image bucket and expanded exam-name constraint are applied.
3. In Authentication > Providers, enable Email. For the simplest first test, you may disable email confirmation; if enabled, users must verify their email before signing in.
4. In Streamlit Community Cloud > your app > Settings > Secrets, add:

```toml
[supabase]
url = "https://YOUR_PROJECT_REF.supabase.co"
anon_key = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
```

5. Save secrets and restart/redeploy the app.
6. Register two test accounts and confirm each account only sees its own exam history.

The SQL creates a private profile table, private exam-attempt table with Row Level Security, and a public profile-picture bucket. Never put a Supabase service-role key in the app or GitHub. The signup form collects full name, father's name, birthdate, gender, city, country, email, mobile and optional profile picture. Passwords are handled by Supabase Auth.

Profile image upload requires the `profile-pictures` storage bucket and its policies created by the SQL script. Images are limited to 2 MB and JPG/PNG/WEBP.
