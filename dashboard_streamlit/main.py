"""Streamlit entry point that assembles the dashboard navigation tabs.

Purpose:
    Wire together authentication checks and the individual UI modules that
    render the primary workflows: viewing, importing, linking, and requesting samples.

Usage:
    streamlit run dashboard_streamlit/main.py

Key Sections:
    - check_login_token: ensures session_state contains the logged-in user.
    - Tab layout: registers each workflow module under a Streamlit tab.
"""

from __future__ import annotations

import sys
from pathlib import Path

# When executed as a script (``python dashboard_streamlit/main.py`` or via the
# Streamlit CLI), Python sets ``sys.path[0]`` to the package directory instead of
# the project root.  Ensure the repository root is on sys.path so absolute imports
# like ``dashboard_streamlit.auth`` resolve in those contexts.
if __package__ in {None, ""}:
    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

import streamlit as st

from dashboard_streamlit.auth import check_login_token
from dashboard_streamlit.ui import (
    add_samples,
    import_samples,
    landing,
    link_documents,
    request_samples,
    view_samples,
    inventory,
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
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "View & Filter",
        "Import",
        "Manual Add",
        "Link Documents",
        "Request Samples",
        "Inventory",
    ]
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

with tab6:
    st.session_state["active_tab"] = 6
    inventory.render()
