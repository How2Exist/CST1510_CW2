# Data Hub (Streamlit)

## Run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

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
