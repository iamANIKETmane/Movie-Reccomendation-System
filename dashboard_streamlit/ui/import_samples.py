import streamlit as st
import pandas as pd
import numpy as np
from dashboard_streamlit.api_client import fetch_table
from dashboard_streamlit.utils.convert_uuid import convert_uuid
from dashboard_streamlit.services.file_loader import load_file
from dashboard_streamlit.api_client import import_table_via_api
from dashboard_streamlit.utils.data_cleaning import (
    standardize_column_types,
    remove_json_incompatible,
    match_columns,
    review_matches,         
    manual_matching,
    apply_final_column_mapping,
    clean_and_prepare_for_preview,
)

def process_sample_import(user_df: pd.DataFrame):
    target_df = convert_uuid(fetch_table("samples"))
    if target_df.empty:
        st.warning("No reference data to match against.")
        return

    # Step 1: Standardize types
    user_df = standardize_column_types(user_df)

    # Step 2: Remove JSON-incompatible columns
    user_df = remove_json_incompatible(user_df)

    # Step 3: Attempt fuzzy matching
    target_columns = target_df.columns.tolist()
    corrected, unmatched = match_columns(user_df, target_columns)

    # Step 4: Display fuzzy match UI
    st.subheader("🔍 Review Matched Columns")
    user_choices = {}
    for orig, match in corrected.items():
        with st.expander(f"`{orig}` → `{match}`", expanded=True):
            choice = st.radio(
                f"Accept this match for `{orig}`?",
                ["", "Accept", "Reject"],
                key=f"fuzzy_{orig}"
            )
            user_choices[orig] = choice

    # Step 5: Finalize fuzzy matches
    final_matches, still_unmatched = review_matches(corrected, st.session_state)

    # Step 6: Handle manual matching
    st.subheader("❌ Unmatched Columns")
    manual_matches = {}
    unresolved = []
    skipped = []

    for col in still_unmatched:
        choice = st.selectbox(
            f"Map unmatched column '{col}' to:",
            options=[""] + ["none"] + target_columns,
            index=0,
            key=f"manual_{col}"
        )
        if choice == "none":
            st.info(f"'{col}' will be skipped.")
            skipped.append(col)
        elif choice:
            manual_matches[col] = choice
        else:
            st.warning(f"You must select a match for '{col}' to continue.")
            unresolved.append(col)

    if unresolved:
        st.warning("⏸ Please resolve all unmatched columns before continuing.")
        st.stop()

    # Step 7: Rename columns
    final_matches.update(manual_matches)
    if not final_matches:
        st.error("No valid column matches were confirmed. Aborting.")
        return
    
    user_df = apply_final_column_mapping(user_df, final_matches)

    # Step 8: Final cleanup
    cleaned_df = clean_and_prepare_for_preview(user_df)

    # Step 9: Preview and confirm import
    st.subheader("📋 Final Preview Before Import")
    st.dataframe(cleaned_df)

    if st.button("Confirm Import"):
        samples_dict = cleaned_df.to_dict(orient="records")
        result = import_table_via_api(samples_dict)
        if result.get("success"):
            st.success("✅ Import successful!")
        else:
            st.error(f"❌ Import failed: {result.get('error')}")

def render():
    st.header("📥 Import Sample Data")

    import_method = st.radio("Choose import method:", ["Upload File", "From URL"])
    file_source = None

    if import_method == "Upload File":
        uploaded_file = st.file_uploader("Upload a CSV or XLSX file", type=["csv", "xlsx"])
        if uploaded_file:
            file_source = uploaded_file

    elif import_method == "From URL":
        url = st.text_input("Enter direct URL to a CSV or XLSX file")
        if url:
            file_source = url

    if file_source:
        try:
            st.write("🔍 Attempting to load file...")
            df = load_file(file_source)
            st.write("✅ File loaded into DataFrame")
            st.success("✅ File loaded successfully!")
            st.dataframe(df)
            process_sample_import(df)
        except Exception as e:
            st.error(f"❌ Failed to load file: {e}")
            st.exception(e)

