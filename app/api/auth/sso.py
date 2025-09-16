"""Authentication helpers backing the API SSO endpoints.

Purpose:
    Configure OAuth flows and callback handling for enterprise single sign-on.

Usage:
    from app.api.auth import sso

Key Sections:
    - OAuth client setup: registers providers and callback URLs.
    - FastAPI routes: exchange tokens and establish sessions.
"""
# app/api/auth/sso.py

import os
from datetime import datetime, timedelta
from jose import jwt
from app.sso import oauth
from app.settings import settings

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM

def create_login_token(user_email: str, name: str, role: str):
    payload = {
        "sub": user_email,
        "name": name,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=2)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)






