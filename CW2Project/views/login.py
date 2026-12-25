import streamlit as st

from features.auth.auth_service import authenticate, register
from features.auth.session import log_in

st.session_state.setdefault("auth_mode", "login")
mode = st.session_state["auth_mode"]


def _switch_mode():
    st.session_state["auth_mode"] = "register" if mode == "login" else "login"


_, centre, _ = st.columns([1, 1.2, 1])
with centre:
    st.title("📊 Data Hub")

    # One-shot message (e.g. "Account created") carried over from a mode switch.
    notice = st.session_state.pop("auth_notice", None)
    if notice:
        st.success(notice)

    if mode == "login":
        st.subheader("Log in")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", width="stretch")
        if submitted:
            ok, message, canonical = authenticate(username, password)
            if ok:
                log_in(canonical)
                st.rerun()
            else:
                st.error(message)
        st.button("No account? Register", on_click=_switch_mode, width="stretch")

    else:
        st.subheader("Create an account")
        with st.form("register_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Register", type="primary", width="stretch")
        if submitted:
            ok, message = register(username, password, confirm)
            if ok:
                st.session_state["auth_mode"] = "login"
                st.session_state["auth_notice"] = message
                st.rerun()
            else:
                st.error(message)
        st.button("Already have an account? Log in", on_click=_switch_mode, width="stretch")
