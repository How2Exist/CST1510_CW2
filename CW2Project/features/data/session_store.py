import pandas as pd
import streamlit as st

from config import DEFAULT_DATASET_NAME

from .load_data import load_default_dataset

_KEY = "datasets"


def ensure_user_data(username: str) -> None:
    if st.session_state.get("data_owner") == username and _KEY in st.session_state:
        return
    st.session_state["data_owner"] = username
    st.session_state[_KEY] = {}
    st.session_state["active_dataset"] = None
    try:
        st.session_state[_KEY][DEFAULT_DATASET_NAME] = load_default_dataset()
        st.session_state["active_dataset"] = DEFAULT_DATASET_NAME
    except Exception as exc:
        st.session_state["data_error"] = (
            f"Couldn't load the default dataset ({exc}). "
            "You can still import your own CSV on the Manage Data page."
        )


def list_names() -> list[str]:
    return list(st.session_state.get(_KEY, {}).keys())


def get_dataset(name: str) -> pd.DataFrame:
    return st.session_state[_KEY][name].copy()


def set_dataset(name: str, df: pd.DataFrame) -> None:
    st.session_state[_KEY][name] = df.reset_index(drop=True)


def add_dataset(name: str, df: pd.DataFrame, overwrite: bool = False) -> tuple[bool, str]:
    name = name.strip()
    if not name:
        return False, "Give the dataset a name."
    if name in st.session_state[_KEY] and not overwrite:
        return False, f"A dataset named '{name}' already exists."
    st.session_state[_KEY][name] = df.reset_index(drop=True)
    st.session_state["active_dataset"] = name
    return True, f"Saved '{name}' ({len(df)} rows, {df.shape[1]} columns)."


def delete_dataset(name: str) -> None:
    st.session_state[_KEY].pop(name, None)
    if st.session_state.get("active_dataset") == name:
        names = list_names()
        st.session_state["active_dataset"] = names[0] if names else None


def rename_dataset(old: str, new: str) -> tuple[bool, str]:
    new = new.strip()
    if not new:
        return False, "Give the dataset a name."
    if new == old:
        return True, "Name unchanged."
    if new in st.session_state[_KEY]:
        return False, f"A dataset named '{new}' already exists."
    store = st.session_state[_KEY]
    st.session_state[_KEY] = {(new if k == old else k): v for k, v in store.items()}
    if st.session_state.get("active_dataset") == old:
        st.session_state["active_dataset"] = new
    return True, f"Renamed to '{new}'."


def restore_default() -> tuple[bool, str]:
    try:
        df = load_default_dataset()
    except Exception as exc:
        return False, f"Couldn't load the default dataset: {exc}"
    return add_dataset(DEFAULT_DATASET_NAME, df, overwrite=True)


def dataset_selectbox(label: str, key: str) -> str | None:
    names = list_names()
    if not names:
        return None
    if st.session_state.get(key) not in names:
        st.session_state.pop(key, None)
    active = st.session_state.get("active_dataset")
    index = names.index(active) if active in names else 0
    choice = st.selectbox(label, names, index=index, key=key)
    st.session_state["active_dataset"] = choice
    return choice
