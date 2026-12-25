import streamlit as st

from features.ai.groq_client import ask, build_data_context, get_model_name
from features.data.session_store import dataset_selectbox, get_dataset

st.title("🤖 Ask AI")
st.markdown(f"**Model:** `{get_model_name()}`")

name = dataset_selectbox("Dataset the AI can see", key="ai_dataset")
if name is None:
    st.info("No datasets yet. Import one on the **Manage Data** page.")
    st.stop()

# Per-session chat memory. Cleared on logout together with everything else.
history: list[dict] = st.session_state.setdefault("chat_history", [])

top_l, top_r = st.columns([4, 1])
top_l.caption("The AI sees the table (or a sample + statistics if it's large) "
              "and remembers the recent conversation.")
if top_r.button("Clear chat", width="stretch", disabled=not history):
    history.clear()
    st.rerun()

for msg in history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question about your data..."):
    history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown("*Thinking...*")
        try:
            # Rebuilt every turn so edits / dataset switches are picked up.
            reply = ask(history, build_data_context(name, get_dataset(name)))
        except RuntimeError as exc:
            placeholder.error(str(exc))
            history.pop()  # don't keep an unanswered prompt in memory
        else:
            placeholder.markdown(reply)
            history.append({"role": "assistant", "content": reply})
