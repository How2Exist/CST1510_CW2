import pandas as pd
import streamlit as st

from config import DEFAULT_DATASET_NAME, MAX_UPLOAD_MB
from features.data import transforms as tf
from features.data.load_data import read_uploaded_csv
from features.data.session_store import (
    add_dataset,
    dataset_selectbox,
    delete_dataset,
    get_dataset,
    list_names,
    rename_dataset,
    restore_default,
    set_dataset,
)

st.title("✏️ Manage Data")
st.caption("Changes are kept for this session only and are never written to disk.")

# One-shot feedback that must survive st.rerun()
flash = st.session_state.pop("manage_flash", None)
if flash:
    (st.success if flash[0] else st.error)(flash[1])


def flash_and_rerun(ok: bool, message: str):
    st.session_state["manage_flash"] = (ok, message)
    st.rerun()


tab_edit, tab_cols, tab_import, tab_ds = st.tabs(
    ["Edit rows", "Columns", "Import CSV", "Datasets"]
)

# ---- Import -----------------------------------------------------------------
with tab_import:
    st.write(f"Upload a `.csv` file (max {MAX_UPLOAD_MB} MB). It's only visible to you.")
    up_key = st.session_state.setdefault("upload_nonce", 0)
    with st.form(f"import_form_{up_key}"):
        file = st.file_uploader("CSV file", type=["csv"], key=f"uploader_{up_key}")
        custom_name = st.text_input("Dataset name (optional, defaults to the file name)")
        overwrite = st.checkbox("Overwrite if the name already exists")
        go = st.form_submit_button("Import", type="primary")
    if go:
        if file is None:
            st.error("Choose a file first.")
        else:
            try:
                new_df = read_uploaded_csv(file)
            except ValueError as exc:
                st.error(str(exc))
            else:
                ds_name = custom_name.strip() or file.name.rsplit(".", 1)[0]
                ok, msg = add_dataset(ds_name, new_df, overwrite=overwrite)
                if ok:
                    st.session_state["upload_nonce"] += 1  # resets the uploader
                flash_and_rerun(ok, msg) if ok else st.error(msg)

if not list_names():
    with tab_edit:
        st.info("No datasets yet. Import a CSV on the **Import CSV** tab.")
    with tab_ds:
        if st.button("Restore the default dataset"):
            flash_and_rerun(*restore_default())
    st.stop()

# ---- Dataset picker (shared by the other tabs) ----------------------------------
name = dataset_selectbox("Dataset to work on", key="manage_dataset")
original = get_dataset(name)
# Bumping this resets the data_editor widget (after save / discard / schema change)
version = st.session_state.setdefault(f"ver_{name}", 0)


def bump():
    st.session_state[f"ver_{name}"] = version + 1


# ---- Edit rows ----------------------------------------------------------------
with tab_edit:
    st.write("Edit cells directly, add rows with the **+** row at the bottom, "
             "and delete rows by ticking them on the left and pressing Delete.")
    edited = st.data_editor(
        original,
        num_rows="dynamic",
        height=420,
        width="stretch",
        key=f"editor_{name}_{version}",
    )
    dirty = not edited.reset_index(drop=True).equals(original.reset_index(drop=True))
    b1, b2, b3 = st.columns([1, 1, 3])
    if b1.button("💾 Save changes", type="primary", disabled=not dirty):
        set_dataset(name, edited)
        bump()
        flash_and_rerun(True, f"Saved changes to '{name}'.")
    if b2.button("↩️ Discard", disabled=not dirty):
        bump()
        st.rerun()
    b3.caption("● Unsaved changes" if dirty else "No unsaved changes")

# ---- Columns ------------------------------------------------------------------
with tab_cols:
    if dirty:
        st.warning("You have unsaved row edits. Save or discard them before changing "
                   "columns, or they'll be lost.")
    c_add, c_ren, c_drop = st.columns(3)

    with c_add, st.form("add_col"):
        st.markdown("**Add column**")
        new_col = st.text_input("Name")
        kind = st.selectbox("Type", ["Text", "Number"])
        if st.form_submit_button("Add"):
            new_col = new_col.strip()
            if not new_col:
                flash_and_rerun(False, "Give the column a name.")
            elif new_col in original.columns:
                flash_and_rerun(False, f"Column '{new_col}' already exists.")
            else:
                original[new_col] = pd.Series(
                    [None] * len(original), dtype="float64" if kind == "Number" else "object"
                )
                set_dataset(name, original)
                bump()
                flash_and_rerun(True, f"Added column '{new_col}'.")

    with c_ren, st.form("rename_col"):
        st.markdown("**Rename column**")
        old_col = st.selectbox("Column", list(original.columns), key="ren_old")
        new_name = st.text_input("New name")
        if st.form_submit_button("Rename"):
            new_name = new_name.strip()
            if not new_name:
                flash_and_rerun(False, "Give the column a new name.")
            elif new_name in original.columns and new_name != old_col:
                flash_and_rerun(False, f"Column '{new_name}' already exists.")
            else:
                set_dataset(name, original.rename(columns={old_col: new_name}))
                bump()
                flash_and_rerun(True, f"Renamed '{old_col}' to '{new_name}'.")

    with c_drop, st.form("drop_col"):
        st.markdown("**Drop columns**")
        to_drop = st.multiselect("Columns", list(original.columns), key="drop_cols")
        if st.form_submit_button("Drop"):
            if not to_drop:
                flash_and_rerun(False, "Pick at least one column.")
            elif len(to_drop) == len(original.columns):
                flash_and_rerun(False, "A dataset needs at least one column.")
            else:
                set_dataset(name, original.drop(columns=to_drop))
                bump()
                flash_and_rerun(True, f"Dropped {len(to_drop)} column(s).")

# ---- Datasets -------------------------------------------------------------------
with tab_ds:
    st.markdown(f"**Current dataset:** `{name}`  ·  {len(original):,} rows × {original.shape[1]} columns")

    r1, r2 = st.columns(2)
    with r1, st.form("rename_ds"):
        new_ds_name = st.text_input("Rename to", value=name)
        if st.form_submit_button("Rename dataset"):
            ok, msg = rename_dataset(name, new_ds_name)
            flash_and_rerun(ok, msg)
    with r2, st.form("dup_ds"):
        copy_name = st.text_input("Duplicate as", value=f"{name} copy")
        if st.form_submit_button("Duplicate dataset"):
            flash_and_rerun(*add_dataset(copy_name, original))

    d1, d2, d3 = st.columns(3)
    d1.download_button(
        "⬇️ Download as CSV",
        tf.to_csv_bytes(original),
        file_name=f"{name.replace(' ', '_')}.csv",
        mime="text/csv",
        width="stretch",
    )
    if d2.button("🗑️ Delete dataset", width="stretch"):
        st.session_state["confirm_delete"] = name
    if d3.button("♻️ Restore default dataset", width="stretch",
                 help=f"Re-adds '{DEFAULT_DATASET_NAME}' in its original, unedited state."):
        flash_and_rerun(*restore_default())

    if st.session_state.get("confirm_delete") == name:
        st.warning(f"Delete **{name}**? This can't be undone (restore the default to get it back).")
        y, n = st.columns(2)
        if y.button("Yes, delete", type="primary"):
            delete_dataset(name)
            st.session_state.pop("confirm_delete", None)
            st.session_state.pop("manage_dataset", None)
            flash_and_rerun(True, f"Deleted '{name}'.")
        if n.button("Cancel"):
            st.session_state.pop("confirm_delete", None)
            st.rerun()
