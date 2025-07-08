import pandas as pd
import requests
import streamlit as st
from app.core.settings import settings

API_BASE = settings.API_BASE
# -------- Samples --------

def fetch_samples():
    try:
        response = requests.get(f"{API_BASE}/samples")
        response.raise_for_status()
        return pd.DataFrame(response.json())
    except Exception as e:
        st.error(f"Request failed: {e}")
        return pd.DataFrame()

def import_samples_via_api(samples_data: list[dict]) -> dict:
    try:
        response = requests.post(
            f"{API_BASE}/samples/import",  # assuming this is your endpoint
            json={"samples": samples_data}
        )
        response.raise_for_status()
        return {"success": True, "response": response.json()}
    except requests.RequestException as e:
        return {"success": False, "error": str(e)}


# -------- Requests --------

def fetch_sample_requests():
    try:
        response = requests.get(f"{API_BASE}/requests")
        response.raise_for_status()
        return pd.DataFrame(response.json())
    except Exception as e:
        st.error(f"Error fetching requests: {e}")
        return pd.DataFrame()


# -------- Generic Table Fetch (Direct DB) --------

from sqlalchemy import text
from app.db.session import SessionLocal

def fetch_table(table_name: str) -> pd.DataFrame:
    try:
        with SessionLocal() as session:
            result = pd.read_sql_table(table_name, session.bind)
        return result
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()

def post_linked_document(project: str, link: str):
    try:
        resp = requests.post(f"{API_BASE}/linked-documents", json={"project": project, "link": link})
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Failed to save document link: {e}")
        return None

def post_sample_request(project: str, sample_id: str, start_date, end_date, status="pending"):
    try:
        resp = requests.post(f"{API_BASE}/sample-requests", json={
            "project": project,
            "sample_id": sample_id,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "status": status
        })
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Failed to submit request: {e}")
        return None

def post_linked_document(project: str, link: str):
    try:
        resp = requests.post(f"{API_BASE}/linked-documents", json={
            "project": project,
            "link": link
        })
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Failed to save document link: {e}")
        return None
    
def post_sample_request(project: str, sample_id: str, start_date, end_date, status="pending"):
    try:
        resp = requests.post(f"{API_BASE}/sample-requests", json={
            "project": project,
            "sample_id": sample_id,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "status": status
        })
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        st.error(f"Failed to submit request: {e}")
        return None
