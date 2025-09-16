"""Streamlit page component for the View Samples workflow.

Purpose:
    Render the interactive UI that guides users through the View Samples process.

Usage:
    from dashboard_streamlit.ui import view_samples
    view_samples.render()

Key Sections:
    - render(): constructs the Streamlit layout and triggers supporting services.
"""
import streamlit as st
from dashboard_streamlit.api_client import fetch_table
from dashboard_streamlit.utils.convert_uuid import convert_uuid

@st.cache_data(ttl=60)  # cache data for 60 seconds unless manually refreshed
def load_samples():
    return convert_uuid(fetch_table("samples"))

def render():
    st.header("View and Filter Samples")

    # Optional manual refresh
    if st.button("Refresh Refresh Data"):
        st.cache_data.clear()
        st.experimental_rerun()

    df = load_samples()

    if not df.empty:
        categories = df.columns.tolist()
        filters = {}

        with st.container():
            for col in categories:
                options = df[col].dropna().unique().tolist()
                selected = st.multiselect(f"Filter by {col}", options)
                if selected:
                    filters[col] = selected

        filtered_df = df.copy()
        for col, vals in filters.items():
            filtered_df = filtered_df[filtered_df[col].isin(vals)]

        st.dataframe(filtered_df)

        st.download_button("Download Download Filtered Table", filtered_df.to_csv(index=False), "filtered_samples.csv")

        if st.button("Reset Filters"):
            st.rerun()
    else:
        st.warning("No data found in 'samples' table.")








