import streamlit as st

from features.data import transforms as tf
from features.data.session_store import dataset_selectbox, get_dataset

st.title("📋 View Data")

if err := st.session_state.get("data_error"):
    st.warning(err)

name = dataset_selectbox("Dataset", key="view_dataset")
if name is None:
    st.info("No datasets yet. Import one on the **Manage Data** page.")
    st.stop()

df = get_dataset(name)
columns = list(df.columns)

# ---- controls -------------------------------------------------------------
c1, c2, c3 = st.columns([2, 1, 3])
sort_col = c1.selectbox("Sort by", ["(original order)"] + columns, key="view_sort")
order = c2.radio("Order", ["Ascending", "Descending"], key="view_order", horizontal=False)
shown_cols = c3.multiselect("Columns shown", columns, default=columns, key="view_cols")

filter_cols = st.multiselect("Filter on columns", columns, key="view_filter_cols")

filtered = df
if filter_cols:
    with st.container(border=True):
        for col in filter_cols:
            series = df[col].dropna()
            if series.empty:
                st.caption(f"`{col}` has no values to filter on.")
            elif tf.is_numeric(df[col]):
                lo, hi = series.min(), series.max()
                if lo == hi:
                    st.caption(f"`{col}` has a single value ({lo}).")
                    continue
                is_int = str(df[col].dtype).lower().startswith("int")
                lo, hi = (int(lo), int(hi)) if is_int else (float(lo), float(hi))
                low, high = st.slider(f"{col} (min – max)", lo, hi, (lo, hi), key=f"view_rng_{col}")
                filtered = tf.filter_numeric_range(filtered, col, low, high)
            elif series.nunique() <= 50:
                picked = st.multiselect(f"{col} is one of", sorted(series.astype(str).unique()),
                                        key=f"view_in_{col}")
                if picked:
                    filtered = filtered[filtered[col].astype(str).isin(picked)]
            else:
                text = st.text_input(f"{col} contains", key=f"view_txt_{col}")
                filtered = tf.filter_text_contains(filtered, col, text)

if sort_col != "(original order)":
    filtered = tf.sort_df(filtered, sort_col, ascending=(order == "Ascending"))

if shown_cols:
    filtered = filtered[shown_cols]

# ---- output ---------------------------------------------------------------
m1, m2, m3 = st.columns(3)
m1.metric("Rows shown", f"{len(filtered):,}", delta=f"of {len(df):,}", delta_color="off")
m2.metric("Columns shown", len(filtered.columns), delta=f"of {len(columns)}", delta_color="off")
m3.download_button(
    "⬇️ Download current view (CSV)",
    tf.to_csv_bytes(filtered),
    file_name=f"{name.replace(' ', '_')}_view.csv",
    mime="text/csv",
    width="stretch",
)

# Fixed height => the table scrolls inside itself instead of stretching the page.
st.dataframe(filtered, height=420, width="stretch", hide_index=True)

with st.expander("Summary statistics (count, min, max, mean, ...)"):
    if filtered.empty:
        st.write("Nothing to summarise.")
    else:
        st.dataframe(filtered.describe(include="all").T, width="stretch")
