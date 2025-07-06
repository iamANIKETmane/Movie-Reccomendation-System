from sqlalchemy import text
import streamlit as st
import os
from jose import jwt, JWTError
import os
import streamlit as st
from app.core.settings import settings 

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM

def check_login_token_2():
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
        except JWTError:
            st.error("❌ Invalid or expired login token. Please log in again.")
            st.stop()

def check_login_token():
    st.write("🛂 Running check_login_token")
    st.write("🔍 Params:", st.query_params)

    params = st.query_params

    if "token" in params and "login_checked" not in st.session_state:
        st.write("✅ Token detected:", params["token"])  # new line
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
    else:
        st.write("🚫 No token or already checked.")

