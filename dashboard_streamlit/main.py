from dashboard_streamlit.ui import landing, view_samples, import_samples, add_samples, link_documents, request_samples
import streamlit as st
from dashboard_streamlit.auth import check_login_token

check_login_token()

#temporar ily set a user in session state for development purposes
if "user" not in st.session_state:
    st.session_state["user"] = {
        "email": "dev@example.com",
        "name": "Developer",
        "role": "admin",
        "token": "dev-token"  # Optional, if used in headers
    }

if "user" not in st.session_state:
    landing.render()
    st.warning("🔐 Please log in to access the dashboard.")
    st.stop()
else:
    st.set_page_config(page_title="Sample Dashboard", layout="wide")
    st.title("Sample Tracking Dashboard")
    st.write(f"✅ Logged in as **{st.session_state['user']['email']}**")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "View & Filter", "Import", "Manual Add", "Link Documents", "Request Samples"
    ])

    with tab1: view_samples.render()
    with tab2: import_samples.render()
    with tab3: add_samples.render()
    with tab4: link_documents.render()
    with tab5: request_samples.render()