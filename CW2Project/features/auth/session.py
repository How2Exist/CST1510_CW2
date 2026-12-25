import streamlit as st


def is_logged_in() -> bool:
    return bool(st.session_state.get("logged_in", False))


def current_user() -> str | None:
    return st.session_state.get("username")


def log_in(username: str) -> None:
    st.session_state.clear()
    st.session_state["logged_in"] = True
    st.session_state["username"] = username


def log_out() -> None:
    st.session_state.clear()
