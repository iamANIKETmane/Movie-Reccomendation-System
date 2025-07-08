import streamlit as st
import pandas as pd
from dashboard_streamlit.services.api import fetch_samples
from dashboard_streamlit.utils.convert_uuid import convert_uuid
from dashboard_streamlit.utils.match import fuzzy_match_columns
from dashboard_streamlit.utils.data_cleaning import clean_for_json
from dashboard_streamlit.services.file_loader import load_file
from dashboard_streamlit.api_client import import_samples_via_api
import numpy as np
import math

def process_sample_import(user_df: pd.DataFrame):
    target_df = convert_uuid(fetch_samples())
    if target_df.empty:
        st.warning("No reference data to match against.")
        return

    # Clean invalid JSON float values
    user_df = clean_for_json(user_df)

    corrected_columns = fuzzy_match_columns(user_df.columns, target_df.columns)
    matched = corrected_columns["matched"]
    unmatched = corrected_columns["unmatched"]

    #Fuzzy match debug
    st.subheader("🔍 Review Matched Columns")

    rejected_columns = []
    approved_matches = {}

    # Show matched columns with reject buttons
    if corrected_columns["matched"]:
        for src_col, matched_col in corrected_columns["matched"].items():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"- `{src_col}` → `{matched_col}`")
            with col2:
                if st.button(f"❌ Reject", key=f"reject_{src_col}"):
                    rejected_columns.append(src_col)
                else:
                    approved_matches[src_col] = matched_col
    else:
        st.write("No fuzzy matches were found.")

    # Combine rejected with unmatched for manual mapping
    all_unmatched = corrected_columns["unmatched"] + rejected_columns
    manual_matches = {}

    st.subheader("❌ Unmatched or Rejected Columns")
    for col in all_unmatched:
        manual = st.selectbox(
            f"Map column '{col}' to:", [""] + list(target_df.columns),
            key=f"manual_{col}"
        )
        if manual:
            manual_matches[col] = manual

    # Columns still unmatched
    unmatched_after_manual = [col for col in all_unmatched if col not in manual_matches]

    if unmatched_after_manual:
        st.warning(
            f"The following columns could not be matched: {unmatched_after_manual}. "
            "Please contact an administrator if you'd like to add these to the system."
    )
        
    # Apply final column mappings
    final_matches = {**approved_matches, **manual_matches}
    user_df = user_df.rename(columns=final_matches)
    user_df = user_df[list(final_matches.values())]


    #DEBUG: find where the nans 
    for col in user_df.columns:
        for idx, val in enumerate(user_df[col]):
            if isinstance(val, float) and (math.isinf(val) or math.isnan(val)):
                raise ValueError(f"Invalid float in column '{col}' at row {idx}: {val}")
            if pd.isna(val):
                raise ValueError(f"Missing value in column '{col}' at row {idx}")

    #validate there's no NaN/Inf left
    if user_df.isin([np.inf, -np.inf]).any().any():
        st.error("❌ Data still contains infinite values.")
    elif user_df.isna().any().any():
        st.error("❌ Data still contains null values.")

    if st.button("Confirm Import"):
        samples_dict = user_df.to_dict(orient="records")
        result = import_samples_via_api(samples_dict)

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

