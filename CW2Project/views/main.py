import streamlit as st

from features.auth.session import current_user

st.title("📊 Data Hub")
st.write(f"Welcome, **{current_user()}**.")
st.write(
    "Data Hub lets you explore, clean and question tabular data. It starts with a "
    "public sample dataset (iris), and you can import your own CSV files. "
    "Everything you change lives only in your current session: other users can't "
    "see it, and it's discarded when you log out."
)

st.subheader("Pages")
c1, c2, c3 = st.columns(3)
with c1:
    with st.container(border=True):
        st.markdown("#### 📋 View Data")
        st.write("Browse a dataset in a scrollable table. Sort, filter, pick columns, "
                 "see summary statistics and download the result.")
        st.page_link("views/view_data.py", label="Open View Data")
with c2:
    with st.container(border=True):
        st.markdown("#### ✏️ Manage Data")
        st.write("Import CSVs, add / edit / delete rows, add / rename / drop columns, "
                 "and rename, duplicate or delete whole datasets.")
        st.page_link("views/manage_data.py", label="Open Manage Data")
with c3:
    with st.container(border=True):
        st.markdown("#### 🤖 Ask AI")
        st.write("Chat with an AI model (via Groq) about the dataset you select. "
                 "It remembers the conversation until you clear it or log out.")
        st.page_link("views/ask_ai.py", label="Open Ask AI")
