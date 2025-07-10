import streamlit as st
from dashboard_streamlit.api_client import post_object_via_api 

def render():
    st.header("Link to External Documents")
    project = st.text_input("Project Name")
    link = st.text_input("Document Link (Google Drive, Dropbox, etc.)")

    if st.button("Save Link"):
        payload = {"project": project, "link": link}
        result = post_object_via_api("linked-documents", payload)        
        if result:
            st.success("Link saved successfully.")
