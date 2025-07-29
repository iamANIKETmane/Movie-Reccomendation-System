from sqlalchemy import text
import streamlit as st
import os
from jose import jwt, JWTError
import os
import streamlit as st
from app.settings import settings 

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM

def check_login_token():
    if settings.DEV_MODE:
        # 🔓 Inject a fake user in dev mode
        st.session_state["user"] = {
            "email": "dev@example.com",
            "name": "Dev User",
            "role": "admin",
        }
        st.session_state["login_checked"] = True
        return

    # 👇 Normal behavior (parse JWT token from query string)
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
        except JWTError as e:
            st.error(f"❌ Invalid or expired login token: {e}")
            st.stop()


