"""Streamlit entry point that assembles the dashboard navigation tabs.

Purpose:
    Wire together authentication checks and the individual UI modules that
    render the primary workflows: viewing, importing, linking, and requesting samples.

Usage:
    streamlit run dashboard_streamlit/streamlit_app.py
    (This module is imported by the Streamlit app wrapper.)

Key Sections:
    - check_login_token: ensures session_state contains the logged-in user.
    - Tab layout: registers each workflow module under a Streamlit tab.
"""

import streamlit as st

from dashboard_streamlit.auth import check_login_token
from dashboard_streamlit.ui import (
    add_samples,
    import_samples,
    landing,
    link_documents,
    request_samples,
    view_samples,
)

check_login_token()

# Provide a deterministic user profile when no token is present (e.g., dev mode).
if "user" not in st.session_state:
    st.session_state["user"] = {
        "email": "dev@example.com",
        "name": "Developer",
        "role": "admin",
        "token": "dev-token",
    }

st.set_page_config(page_title="Sample Dashboard", layout="wide")
st.title("Sample Tracking Dashboard")
st.write(f"Logged in as **{st.session_state['user']['email']}**")

# Instantiate the main navigation tabs and render their associated modules.
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["View & Filter", "Import", "Manual Add", "Link Documents", "Request Samples"]
)

if "active_tab" not in st.session_state:
    st.session_state["active_tab"] = 0

with tab1:
    if st.session_state["active_tab"] != 1:
        st.cache_data.clear()
    st.session_state["active_tab"] = 1
    view_samples.render()

with tab2:
    st.session_state["active_tab"] = 2
    import_samples.render()

with tab3:
    st.session_state["active_tab"] = 3
    add_samples.render()

with tab4:
    st.session_state["active_tab"] = 4
    link_documents.render()

with tab5:
    st.session_state["active_tab"] = 5
    request_samples.render()
