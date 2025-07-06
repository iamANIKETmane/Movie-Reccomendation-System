import streamlit as st
from dashboard_streamlit.services.api import fetch_table
from dashboard_streamlit.utils.convert import convert_uuid_columns_to_str

def render():
    st.header("View and Filter Samples")
    df = convert_uuid_columns_to_str(fetch_table("samples"))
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
        st.download_button("Download Filtered Table", filtered_df.to_csv(index=False), "filtered_samples.csv")
        if st.button("Reset Filters"):
            st.rerun()
    else:
        st.warning("No data found in 'samples' table.")
