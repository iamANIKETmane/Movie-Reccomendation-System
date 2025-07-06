import pandas as pd
from sqlalchemy import text
from app.db.session import SessionLocal
import streamlit as st

def fetch_table(table_name):
    try:
        with SessionLocal() as session:
            result = pd.read_sql_table(table_name, session.bind)
        return result
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()
