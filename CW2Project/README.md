# Data Hub (Streamlit)

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
streamlit run app.py
```
If you already have a `.streamlit/secrets.toml`, the app reads either
`GROQ_API_KEY = "..."` or a `[groq]` table with `api_key = "..."`.
Optional: `GROQ_MODEL = "..."` to change the model (default in `config.py`).

## Layout
```
app.py                 entry: DB init, login gate, navigation, sidebar
config.py              paths, default dataset URL, limits, default model
views/                 one file per page (login, main, view_data, manage_data, ask_ai)
features/auth/         database.py (SQLite) · security.py (bcrypt) · auth_service.py · session.py
features/data/         fetch_data.py · load_data.py · session_store.py · transforms.py
features/ai/           groq_client.py
data/default/iris.csv  default dataset (downloaded once if missing)
users.db               created on first run (gitignored)
```

## Behaviour notes
- Datasets (default copy + imports) and chat history live in `st.session_state`:
  private per browser session, wiped on logout, never written to disk.
- Logged-in state is also in `st.session_state`: it survives reruns but **not** a
  full browser refresh / new tab.
- The AI is sent the whole table if it's small, otherwise the first 20 rows plus
  summary statistics, and the last 20 chat messages on every turn.
