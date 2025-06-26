from sqlalchemy import text
import streamlit as st
import pandas as pd
import datetime
import difflib
import os
from app.db.session import SessionLocal

#Setup UI
st.set_page_config(page_title="Sample Dashboard", layout="wide")
st.title("Sample Tracking Dashboard")

# Utility functions
def fetch_table(table_name):
    try:
        with SessionLocal() as session:
            result = pd.read_sql_table(table_name, session.bind)
        return result
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()

def get_all_table_names():
    try:
        with SessionLocal() as session:
            result = session.execute(text(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"
            ))
            return [row[0] for row in result]
    except Exception as e:
        st.error(f"Error fetching table names: {e}")
        return []

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["View & Filter", "Import", "Link Documents", "Request Samples"])

# --- View & Filter Tab ---
with tab1:
    st.header("View and Filter Samples")
    df = fetch_table("samples")
    if not df.empty:
        categories = df.columns.tolist()
        filter_container = st.container()
        filters = {}
        with filter_container:
            for col in categories:
                options = df[col].dropna().unique().tolist()
                selected = st.multiselect(f"Filter by {col}", options)
                if selected:
                    filters[col] = selected
        filtered_df = df.copy()
        for col, vals in filters.items():
            filtered_df = filtered_df[filtered_df[col].isin(vals)]
        st.dataframe(filtered_df)
        st.download_button("Download Filtered Table", filtered_df.to_csv(index=False), "filtered_samples.csv")
        if st.button("Reset Filters"):
            st.experimental_rerun()
    else:
        st.warning("No data found in 'samples' table.")

# --- Import Tab ---
with tab2:
    st.header("Import Sample Data")
    uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])
    if uploaded_file:
        user_df = pd.read_csv(uploaded_file)
        target_df = fetch_table("samples")
        if not target_df.empty:
            corrected_columns = {}
            unmatched_columns = []
            for col in user_df.columns:
                matches = difflib.get_close_matches(col, target_df.columns, n=1, cutoff=0.7)
                if matches:
                    new_name = st.selectbox(f"Match for '{col}'", [col, matches[0]])
                    corrected_columns[col] = new_name
                else:
                    st.warning(f"No match found for column '{col}'")
                    if st.checkbox(f"Request admin approval to add '{col}'?"):
                        st.info("Admin has been notified for approval.")
                    else:
                        unmatched_columns.append(col)
            user_df.rename(columns=corrected_columns, inplace=True)
            user_df.drop(columns=unmatched_columns, inplace=True)
            if st.button("Confirm Import"):
                try:
                    user_df.to_sql("samples", con=engine, if_exists='append', index=False)
                    st.success("Data imported successfully!")
                except Exception as e:
                    st.error(f"Failed to import data: {e}")
        else:
            st.warning("Target table 'samples' not available.")

# --- Link Documents Tab ---
with tab3:
    st.header("Link to External Documents")
    project = st.text_input("Project Name")
    doc_link = st.text_input("Document Link (Google Drive, Dropbox, etc.)")
    if st.button("Save Link"):
        try:
            with SessionLocal() as session:
                session.execute(text("INSERT INTO linked_documents (project, link) VALUES (:project, :link)"),
                             {"project": project, "link": doc_link})
            st.success("Link saved successfully.")
        except Exception as e:
            st.error(f"Failed to save link: {e}")

# --- Request Samples Tab ---
with tab4:
    st.header("Submit Sample Request")
    request_project = st.text_input("Project")
    request_sample = st.text_input("Sample Number")
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    if st.button("Submit Request"):
        existing_requests = fetch_table("sample_requests")
        overlap = existing_requests[
            (existing_requests["sample_number"] == request_sample) &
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
                    INSERT INTO sample_requests (project, sample_number, start_date, end_date, status)
                    VALUES (:project, :sample, :start, :end, :status)
                """), {
                    "project": request_project,
                    "sample": request_sample,
                    "start": str(start_date),
                    "end": str(end_date),
                    "status": "pending"
                })
            st.success("Sample request submitted.")
        except Exception as e:
            st.error(f"Failed to submit request: {e}")
