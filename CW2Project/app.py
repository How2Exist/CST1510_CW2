import streamlit as st

from features.auth.database import init_db
from features.auth.session import current_user, is_logged_in, log_out
from features.data.session_store import ensure_user_data

st.set_page_config(page_title="Data Hub", page_icon="📊", layout="wide")
init_db()

if is_logged_in():
    ensure_user_data(current_user())

    main = st.Page("views/main.py", title="Main", icon="🏠", default=True)
    view = st.Page("views/view_data.py", title="View Data", icon="📋")
    manage = st.Page("views/manage_data.py", title="Manage Data", icon="✏️")
    ask_ai = st.Page("views/ask_ai.py", title="Ask AI", icon="🤖")

    pg = st.navigation([main, view, manage, ask_ai], position="hidden")

    with st.sidebar:
        st.caption(f"Signed in as **{current_user()}**")
        st.button("Log out", icon="🚪", on_click=log_out, width="stretch")
        st.divider()
        st.page_link(main)
        st.page_link(view)
        st.page_link(manage)
        st.page_link(ask_ai)
else:
    pg = st.navigation(
        [st.Page("views/login.py", title="Login", default=True)], position="hidden"
    )
    st.markdown(
        "<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']"
        "{display:none}</style>",
        unsafe_allow_html=True,
    )

pg.run()
