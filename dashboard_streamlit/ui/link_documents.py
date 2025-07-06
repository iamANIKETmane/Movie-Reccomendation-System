import streamlit as st
from dashboard_streamlit.services.api import post_linked_document

def render():
    st.header("Link to External Documents")
    project = st.text_input("Project Name")
    doc_link = st.text_input("Document Link (Google Drive, Dropbox, etc.)")

    if st.button("Save Link"):
        result = post_linked_document(project, doc_link)
        if result:
            st.success("Link saved successfully.")
