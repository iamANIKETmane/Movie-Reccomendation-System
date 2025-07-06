from sqlalchemy import text
from app.db.session import SessionLocal, engine
import streamlit as st
import pandas as pd
from dashboard_streamlit.config import SECRET_KEY, ALGORITHM, SSO_LOGIN_URL


def render():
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