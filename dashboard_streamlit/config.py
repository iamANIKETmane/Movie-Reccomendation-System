
import os

API_BASE = "http://127.0.0.1:8000/login"
SSO_LOGIN_URL = "http://127.0.0.1:8000/login"
SECRET_KEY = os.getenv("APP_SECRET", "super-secret")  # Same as backend
ALGORITHM = "HS256"