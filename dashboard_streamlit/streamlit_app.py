from sqlalchemy import text
from app.db.session import SessionLocal, engine
import streamlit as st
import pandas as pd
import datetime
import difflib
import os
import requests
import uuid
import chardet
from io import BytesIO, IOBase
from jose import jwt, JWTError

#API_BASE = "http://localhost:8000"  # Or your deployed server URL
API_BASE = "http://127.0.0.1:8000/login"
SSO_LOGIN_URL = "http://127.0.0.1:8000/login"
SECRET_KEY = os.getenv("APP_SECRET", "super-secret")  # Same as backend
ALGORITHM = "HS256"

params = st.query_params

# Only decode token if user not already in session
if "token" in params and "login_checked" not in st.session_state:
    token = params["token"]
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        st.session_state["user"] = {
            "email": decoded["sub"],
            "name": decoded.get("name"),
            "role": decoded.get("role"),
        }
        st.session_state["login_checked"] = True  # Prevent rerun loop
        st.query_params.clear()
        st.rerun()
    except JWTError:
        st.error("❌ Invalid or expired login token. Please log in again.")
        st.stop()

#so ugly, need to modularize this app
def render_landing():
    st.set_page_config(page_title="Sample Tracking | Login", layout="centered")

    st.title("🧪 Sample Tracking System")
    st.markdown("Welcome! Please log in with your institutional account to continue.")

    if st.button("🔐 Log in with NYU Langone account"):
        st.markdown(f"[Click here if not redirected]({SSO_LOGIN_URL})", unsafe_allow_html=True)
        st.query_params["redirect"] = "yes"
        st.rerun()

    if st.query_params.get("redirect") == "yes":
        st.markdown(f"""
            <meta http-equiv="refresh" content="0;url={SSO_LOGIN_URL}">
        """, unsafe_allow_html=True)
#Setup UI
# --- Route user to landing or dashboard ---
if "user" not in st.session_state:
    render_landing()
    st.warning("🔐 Please log in to access the dashboard.")
    st.stop()  # Stop execution after rendering landing
else:
    st.set_page_config(page_title="Sample Dashboard", layout="wide")
    st.title("Sample Tracking Dashboard")
    st.write(f"✅ Logged in as **{st.session_state['user']['email']}**")


# Utility functions
def convert_uuid_columns_to_str(df):
    for col in df.columns:
        if df[col].dtype == "object" and any(isinstance(val, uuid.UUID) for val in df[col].dropna()):
            df[col] = df[col].astype(str)
    return df

def save_link_via_api(project: str, link: str):
    try:
        response = requests.post(f"{API_BASE}/documents", json={"project": project, "link": link})
        response.raise_for_status()
        st.success("Link saved successfully.")
    except Exception as e:
        st.error(f"Failed to save link: {e}")

def fetch_table(table_name):
    try:
        with SessionLocal() as session:
            result = pd.read_sql_table(table_name, session.bind)
        return result
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()
    
def fetch_samples():
    try:
        resp = requests.get(f"{API_BASE}/samples")
        if resp.status_code == 200:
            return pd.DataFrame(resp.json())
        else:
            st.error(f"Failed to fetch samples: {resp.status_code}")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Request failed: {e}")
        return pd.DataFrame()

def fetch_sample_requests():
    try:
        response = requests.get(f"{API_BASE}/requests")  # adjust endpoint name as needed
        response.raise_for_status()
        return pd.DataFrame(response.json())
    except Exception as e:
        st.error(f"Error fetching requests: {e}")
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
    
def import_samples_via_api(df: pd.DataFrame):
    records = df.to_dict(orient="records")
    successes, failures = 0, 0
    for record in records:
        response = requests.post(f"{API_BASE}/samples", json=record)
        if response.status_code == 200:
            successes += 1
        else:
            failures += 1
    st.success(f"Imported {successes} samples.")
    if failures:
        st.warning(f"{failures} samples failed to import.")

def process_sample_import(user_df: pd.DataFrame):
    target_df = convert_uuid_columns_to_str(fetch_samples())
    if target_df.empty:
        st.warning("No reference data to match against.")
        return

    corrected_columns = {}
    unmatched_columns = []

    for col in user_df.columns:
        matches = difflib.get_close_matches(col, target_df.columns, n=1, cutoff=0.7)
        if matches:
            new_name = st.selectbox(f"Match for '{col}'", [col, matches[0]], key=col)
            corrected_columns[col] = new_name
        else:
            st.warning(f"No match found for column '{col}'")
            if st.checkbox(f"Request admin approval to add '{col}'?", key=f"approve_{col}"):

                st.info("Admin has been notified for approval.")
            else:
                unmatched_columns.append(col)

    user_df.rename(columns=corrected_columns, inplace=True)
    user_df.drop(columns=unmatched_columns, inplace=True)

    if st.button("Confirm Import"):
        import_samples_via_api(user_df)

    if st.button("Confirm Import"):
        try:
            user_df.to_sql("samples", con=engine, if_exists='append', index=False)
            st.success("Data imported successfully!")
        except Exception as e:
            st.error(f"Failed to import data: {e}")

def is_url(source) -> bool:
    return isinstance(source, str) and urlparse(source).scheme in ["http", "https"]

def load_file(source) -> pd.DataFrame:
    def try_read_csv(data: bytes) -> pd.DataFrame:
        # Attempt to detect encoding
        result = chardet.detect(data)
        encoding = result["encoding"] or "utf-8"
        try:
            return pd.read_csv(BytesIO(data), encoding=encoding)
        except UnicodeDecodeError:
            return pd.read_csv(BytesIO(data), encoding="latin1")

    if isinstance(source, IOBase):  # Streamlit uploaded file
        ext = source.name.lower()
        data = source.read()
        source.seek(0)  # reset stream
        if ext.endswith(".csv"):
            return try_read_csv(data)
        elif ext.endswith(".xlsx"):
            return pd.read_excel(source)
        else:
            raise ValueError("Unsupported file type. Use CSV or XLSX.")
    
    elif is_url(source):  # Remote file
        resp = requests.get(source)
        resp.raise_for_status()
        content = resp.content
        if source.endswith(".csv"):
            return try_read_csv(content)
        elif source.endswith(".xlsx"):
            return pd.read_excel(BytesIO(content))
        else:
            raise ValueError("Unsupported remote file type. Use CSV or XLSX.")
    
    else:
        raise ValueError("Unsupported file source.")

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["View & Filter", "Import", "Link Documents", "Request Samples"])

# --- View & Filter Tab ---
with tab1:
    st.header("View and Filter Samples")
    df = convert_uuid_columns_to_str(fetch_table("samples"))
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
            st.rerun()
    else:
        st.warning("No data found in 'samples' table.")

# --- Import Tab ---
with tab2:
    st.header("📥 Import Sample Data")

    import_method = st.radio("Choose import method:", ["Upload File", "From URL"])

    file_source = None

    if import_method == "Upload File":
        uploaded_file = st.file_uploader("Upload a CSV or XLSX file", type=["csv", "xlsx"])
        if uploaded_file:
            file_source = uploaded_file

    elif import_method == "From URL":
        url = st.text_input("Enter direct URL to a CSV or XLSX file")
        if url:
            file_source = url

    if file_source:
        try:
            df = load_file(file_source)
            st.success("✅ File loaded successfully!")
            st.dataframe(df.head())  # Preview first few rows
            process_sample_import(df)
        except Exception as e:
            st.error(f"❌ Failed to load file: {e}")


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
            st.success("Sample request submitted.")
        except Exception as e:
            st.error(f"Failed to submit request: {e}")
