# -------------------------------
# streamlit_app.py
# -------------------------------
# Streamlit dashboard prototype for Sample Tracking System
#
# USAGE:
#   1. Activate your environment:
#        conda activate sample-backend
#
#   2. Start the app:
#        streamlit run streamlit_app.py
#
#   3. Open browser:
#        http://localhost:8501
#
#   NOTE:
#     - Requires .env file in project root with DB credentials
#     - Uses psycopg2 for PostgreSQL and pandas for table display
# -------------------------------

import streamlit as st
import pandas as pd
import psycopg2
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Read database credentials
DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")
DB_HOST = os.getenv("POSTGRES_HOST")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

# Set up page
st.set_page_config(page_title="Sample Dashboard", layout="wide")
st.title("🧪 Sample Tracking Dashboard")

try:
    # Connect to PostgreSQL
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )

    # Query sample data
    query = "SELECT * FROM samples ORDER BY received_date DESC LIMIT 100"
    df = pd.read_sql(query, conn)

    # Show filters
    with st.sidebar:
        st.header("Filters")
        status_filter = st.multiselect("Status", options=df["status"].unique(), default=None)
        type_filter = st.multiselect("Sample Type", options=df["sample_type"].unique(), default=None)

    if status_filter:
        df = df[df["status"].isin(status_filter)]
    if type_filter:
        df = df[df["sample_type"].isin(type_filter)]

    # Display
    st.subheader("Sample Table")
    st.dataframe(df)

    conn.close()

except Exception as e:
    st.error(f"Database connection failed: {e}")
