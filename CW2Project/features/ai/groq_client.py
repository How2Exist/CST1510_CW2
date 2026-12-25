import pandas as pd
import streamlit as st
from groq import Groq, GroqError

from config import (
    AI_FULL_DATA_CELL_LIMIT,
    AI_MAX_HISTORY_MESSAGES,
    GROQ_DEFAULT_MODEL,
)


def _secret(*path: str):
    try:
        value = st.secrets
        for part in path:
            value = value[part]
        return value
    except Exception:
        return None


def get_api_key() -> str | None:
    return _secret("GROQ_API_KEY") or _secret("groq", "api_key")


def get_model_name() -> str:
    return _secret("GROQ_MODEL") or _secret("groq", "model") or GROQ_DEFAULT_MODEL


@st.cache_resource(show_spinner=False)
def _client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def build_data_context(name: str, df: pd.DataFrame) -> str:
    lines = [
        "You are a data assistant inside a Streamlit app. Answer questions about "
        "the user's dataset below. Be concise. If the answer needs data you were "
        "not given, say so instead of guessing.",
        "",
        f"Dataset name: {name}",
        f"Shape: {df.shape[0]} rows x {df.shape[1]} columns",
        "Columns and dtypes:",
        df.dtypes.astype(str).to_string(),
    ]
    if df.size <= AI_FULL_DATA_CELL_LIMIT:
        lines += ["", "Full data (CSV):", df.to_csv(index=False)]
    else:
        lines += [
            "",
            "The table is large, so only a sample and summary statistics are shown.",
            "First 20 rows (CSV):",
            df.head(20).to_csv(index=False),
            "Summary statistics:",
            df.describe(include="all").to_string(),
        ]
    return "\n".join(lines)


def ask(history: list[dict], data_context: str) -> str:
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError(
            "No Groq API key found. Add GROQ_API_KEY to .streamlit/secrets.toml."
        )
    messages = [{"role": "system", "content": data_context}]
    messages += history[-AI_MAX_HISTORY_MESSAGES:]
    try:
        response = _client(api_key).chat.completions.create(
            model=get_model_name(), messages=messages, temperature=0.3
        )
    except GroqError as exc:
        raise RuntimeError(f"Groq request failed: {exc}") from exc
    return response.choices[0].message.content or "(The model returned an empty reply.)"
