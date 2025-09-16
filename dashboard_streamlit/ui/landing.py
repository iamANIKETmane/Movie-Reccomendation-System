"""Streamlit page component for the Landing workflow.

Purpose:
    Render the interactive UI that guides users through the Landing process.

Usage:
    from dashboard_streamlit.ui import landing
    landing.render()

Key Sections:
    - render(): constructs the Streamlit layout and triggers supporting services.
"""
from sqlalchemy import text
from app.db.session import SessionLocal, engine
import streamlit as st
import pandas as pd
from app.settings import settings

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
SSO_LOGIN_URL = settings.SSO_LOGIN_URL

#def render():
#    st.set_page_config(page_title="Sample Tracking | Login", layout="centered")
#
#    st.title(" Sample Tracking System")
#    st.markdown("Welcome! Please log in with your institutional account to continue.")
#
#    if st.button(" Log in with NYU Langone account"):
#        st.markdown(f"[Click here if not redirected]({SSO_LOGIN_URL})", unsafe_allow_html=True)
#        st.query_params["redirect"] = "yes"
#        st.rerun()
#
#    if st.query_params.get("redirect") == "yes":
#        st.markdown(
#            f"""
#            <script>
#            window.location.href = "{SSO_LOGIN_URL}";
#            </script>
#            """,
#            unsafe_allow_html=True
#        )


def render():
    st.set_page_config(page_title="Sample Tracking | Login", layout="centered")

    st.title("Sample Tracking System")
    st.markdown("Welcome! Please log in with your institutional account to continue.")

    if st.button("Log in with NYU Langone account"):
        st.session_state["redirect_now"] = True
        st.rerun()

    if st.session_state.get("redirect_now"):
        st.session_state.pop("redirect_now")
        st.markdown(
            f"""
            <meta http-equiv="refresh" content="0;URL='{SSO_LOGIN_URL}'" />
            <p>Redirecting... <a href="{SSO_LOGIN_URL}">Click here if not redirected.</a></p>
            """,
            unsafe_allow_html=True
        )
        st.stop()










