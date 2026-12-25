import pandas as pd
import streamlit as st

from config import (
    DEFAULT_DATASET_FILE,
    DEFAULT_DATASET_URL,
    MAX_UPLOAD_MB,
)

from .fetch_data import fetch_csv


@st.cache_data(show_spinner=False)
def load_default_dataset() -> pd.DataFrame:
    if DEFAULT_DATASET_FILE.exists():
        return pd.read_csv(DEFAULT_DATASET_FILE)
    df = fetch_csv(DEFAULT_DATASET_URL)
    DEFAULT_DATASET_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DEFAULT_DATASET_FILE, index=False)
    return df


def read_uploaded_csv(uploaded_file) -> pd.DataFrame:
    if uploaded_file.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"File is larger than {MAX_UPLOAD_MB} MB.")
    try:
        df = pd.read_csv(uploaded_file)
    except pd.errors.EmptyDataError:
        raise ValueError("The file is empty.") from None
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise ValueError(f"Couldn't parse this as a CSV file ({exc}).") from None
    if df.shape[1] == 0:
        raise ValueError("The file has no columns.")
    return df
