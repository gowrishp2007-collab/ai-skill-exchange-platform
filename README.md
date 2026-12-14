# AI-Based Skill Exchange Platform

A Streamlit application for offering and finding skills, matching learners, and tracking learning roadmaps.

## Run locally

From PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run dharshan_app.py
```

Without deployment secrets, the app uses the local SQLite database at `data/skill_exchange.db`.

## Deploy with Streamlit Community Cloud

1. Deploy this GitHub repository with `dharshan_app.py` as the entry point. Select Python 3.13 in the deployment settings.
2. Create a Supabase project with Email authentication enabled.
3. In the Streamlit app settings, add these values under **Secrets**:

   ```toml
   SUPABASE_URL = "https://<project-ref>.supabase.co"
   SUPABASE_PUBLISHABLE_KEY = "<publishable-key>"
   DATABASE_URL = "<Supabase Postgres session-pooler connection string>"
   ```

   Copy the session-pooler connection string from the Supabase dashboard and replace its password placeholder locally. URL-encode special characters in the password. Never commit or share the database password, connection string, or Supabase secrets.

4. Set the Supabase Auth **Site URL** to the deployed Streamlit app URL so email-verification links return to the app.
5. Test sign-up, email verification, sign-in, profile saving, roadmap persistence, and persistence after an app restart.

The app stops with a configuration error if only some deployment settings are present. In hosted mode, its database tables have Row Level Security enabled. The local SQLite database is not copied to Supabase automatically; back up and migrate existing records only after explicit approval.

## Migrate existing SQLite records

After confirming that the Supabase database is empty, run this locally:

```powershell
python migrate_sqlite_to_postgres.py
```

The script creates a local backup, opens SQLite read-only, and prompts separately for the Supabase session-pooler connection URI and database password using hidden input. Paste both only into those local prompts; the script URL-encodes the password and filters extra connection options. Never put either value in chat, source code, or GitHub. It stops if any destination table already contains records.
