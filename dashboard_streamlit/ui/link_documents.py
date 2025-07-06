import streamlit as st
from sqlalchemy import text
from app.db.session import SessionLocal

def render():
    st.header("Link to External Documents")
    project = st.text_input("Project Name")
    doc_link = st.text_input("Document Link (Google Drive, Dropbox, etc.)")

    if st.button("Save Link"):
        try:
            with SessionLocal() as session:
                session.execute(
                    text("INSERT INTO linked_documents (project, link) VALUES (:project, :link)"),
                    {"project": project, "link": doc_link}
                )
                session.commit()
            st.success("Link saved successfully.")
        except Exception as e:
            st.error(f"Failed to save link: {e}")
