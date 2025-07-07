import streamlit as st
import pandas as pd
from dashboard_streamlit.services.api import fetch_samples
from dashboard_streamlit.utils.convert_uuid import convert_uuid
from dashboard_streamlit.utils.match import fuzzy_match_columns
from dashboard_streamlit.services.file_loader import load_file
from dashboard_streamlit.api_client import import_samples_via_api


def process_sample_import(user_df: pd.DataFrame):
    target_df = convert_uuid(fetch_samples())
    if target_df.empty:
        st.warning("No reference data to match against.")
        return

    corrected_columns = fuzzy_match_columns(user_df.columns, target_df.columns)

    user_df.rename(columns=corrected_columns["matched"], inplace=True)
    user_df.drop(columns=corrected_columns["unmatched"], inplace=True)

    if st.button("Confirm Import"):
        import_samples_via_api(user_df)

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
            df = load_file(file_source)
            st.success("✅ File loaded successfully!")
            st.dataframe(df.head())
            process_sample_import(df)
        except Exception as e:
            st.error(f"❌ Failed to load file: {e}")
