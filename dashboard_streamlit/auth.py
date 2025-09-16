"""JWT-based authentication helper for the Streamlit dashboard.

Purpose:
    Interpret the one-time login token delivered to the Streamlit app,
    caching the decoded user profile in Streamlit session state so pages
    know whether the visitor is authenticated.

Usage:
    from dashboard_streamlit.auth import check_login_token
    check_login_token()

Key Sections:
    - Development branch: seeds a fake user when DEV_MODE is enabled.
    - Token branch: reads the `token` query param and decodes the JWT.
"""

import streamlit as st
from jose import JWTError, jwt

from app.settings import settings

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM


def check_login_token() -> None:
    """Populate Streamlit session_state with user info if a token is present."""
    if settings.DEV_MODE:
        # Inject a fake admin user so local UI exploration is frictionless.
        st.session_state["user"] = {
            "email": "dev@example.com",
            "name": "Dev User",
            "role": "admin",
        }
        st.session_state["login_checked"] = True
        return

    # Normal behavior: parse JWT token from the query string on first load.
    params = st.query_params

    if "token" in params and "login_checked" not in st.session_state:
        token = params["token"]
        try:
            decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            st.session_state["user"] = {
                "email": decoded["sub"],
                "name": decoded.get("name"),
                "role": decoded.get("role"),
            }
            st.session_state["login_checked"] = True
            st.query_params.clear()
            st.rerun()
        except JWTError as exc:
            st.error(f"Invalid or expired login token: {exc}")
            st.stop()
