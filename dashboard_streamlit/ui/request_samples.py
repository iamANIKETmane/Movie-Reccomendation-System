import streamlit as st
from sqlalchemy import text
from app.db.session import SessionLocal
from dashboard_streamlit.services.api import fetch_sample_requests, post_sample_request
from dashboard_streamlit.utils.convert_uuid import convert_uuid

def render():
    st.header("Submit Sample Request")
    
    request_project = st.text_input("Project")
    request_sample = st.text_input("Sample Number")
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    if st.button("Submit Request"):
        existing_requests = convert_uuid(fetch_sample_requests())
        overlap = existing_requests[
            (existing_requests["sample_id"] == request_sample) &
            (
                (existing_requests["start_date"] <= str(end_date)) &
                (existing_requests["end_date"] >= str(start_date))
            )
        ]
        if not overlap.empty:
            st.warning("Warning: Conflicting request exists for this sample and time period.")

        result = post_sample_request(
            project=request_project,
            sample_id=request_sample,
            start_date=start_date,
            end_date=end_date
        )

        if result:
            st.success("Sample request submitted.")
