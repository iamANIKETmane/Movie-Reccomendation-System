"""Streamlit page component for the Link Documents workflow.

Purpose:
    Render the interactive UI that guides users through the Link Documents process.

Usage:
    from dashboard_streamlit.ui import link_documents
    link_documents.render()

Key Sections:
    - render(): constructs the Streamlit layout and triggers supporting services.
"""
import streamlit as st
from dashboard_streamlit.api_client import post_object_via_api 

def render():
    st.header("Link to External Documents")
    project = st.text_input("Project Name")
    link = st.text_input("Document Link (Google Drive, Dropbox, etc.)")

    if st.button("Save Link"):
        payload = {"project": project, "link": link}
        # Persist document links to the correct table name.  Previously
        # this attempted to post to a non-existent "linked-documents"
        # endpoint, which caused validation errors.  The documents API
        # endpoint is registered under the pluralised "documents" path.
        result = post_object_via_api("documents", payload)
        if result.get("success"):
            st.success("Link saved successfully.")
        else:
            st.error(f"Failed to save link: {result.get('error')}")






