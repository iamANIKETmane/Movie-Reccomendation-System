"""Minimal Streamlit views for Containers and Aliquots."""

import streamlit as st
import pandas as pd

from dashboard_streamlit.api_client import api_get


def _load(endpoint: str) -> pd.DataFrame:
    data = api_get(endpoint) or []
    if isinstance(data, list):
        return pd.DataFrame(data)
    return pd.DataFrame()


def render():
    st.header("Inventory")

    tabs = st.tabs(["Aliquots", "Containers"])

    with tabs[0]:
        st.subheader("Aliquots")
        df = _load("/aliquots")
        if df.empty:
            st.info("No aliquots found.")
        else:
            st.dataframe(df)

    with tabs[1]:
        st.subheader("Containers")
        df = _load("/containers")
        if df.empty:
            st.info("No containers found.")
        else:
            st.dataframe(df)

