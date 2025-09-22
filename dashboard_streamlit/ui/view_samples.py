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
    if st.button("Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    df = load_samples()

    if not df.empty:
        table_container = st.container()
        filters_container = st.container()

        categories = df.columns.tolist()
        filters = {}

        with filters_container:
            st.subheader("Filter Options")
            for col in categories:
                options = df[col].dropna().unique().tolist()
                selected = st.multiselect(f"Filter by {col}", options)
                if selected:
                    filters[col] = selected

            if st.button("Reset Filters"):
                st.rerun()

        filtered_df = df.copy()
        for col, vals in filters.items():
            filtered_df = filtered_df[filtered_df[col].isin(vals)]

        with table_container:
            st.subheader("Samples")
            st.dataframe(filtered_df)
            st.download_button("Download Filtered Table", filtered_df.to_csv(index=False), "filtered_samples.csv")
    else:
        st.warning("No data found in 'samples' table.")








