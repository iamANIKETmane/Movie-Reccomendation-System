import streamlit as st
from sqlalchemy import text
from app.db.session import SessionLocal
from dashboard_streamlit.services.api import fetch_sample_requests
from dashboard_streamlit.utils.convert_uuid import convert_uuid_columns_to_str

def render():
    st.header("Submit Sample Request")
    
    request_project = st.text_input("Project")
    request_sample = st.text_input("Sample Number")
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    if st.button("Submit Request"):
        # Fetch existing requests to check for conflicts
        existing_requests = convert_uuid_columns_to_str(fetch_sample_requests())

        overlap = existing_requests[
            (existing_requests["sample_id"] == request_sample) &
            (
                (existing_requests["start_date"] <= str(end_date)) &
                (existing_requests["end_date"] >= str(start_date))
            )
        ]

        if not overlap.empty:
            st.warning("Warning: Conflicting request exists for this sample and time period.")

        try:
            with SessionLocal() as session:
                session.execute(text("""
                    INSERT INTO sample_requests (project, sample_id, start_date, end_date, status)
                    VALUES (:project, :sample, :start, :end, :status)
                """), {
                    "project": request_project,
                    "sample": request_sample,
                    "start": str(start_date),
                    "end": str(end_date),
                    "status": "pending"
                })
                session.commit()
            st.success("Sample request submitted.")
        except Exception as e:
            st.error(f"Failed to submit request: {e}")
