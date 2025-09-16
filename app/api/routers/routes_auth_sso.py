"""FastAPI routes serving SSO authentication operations.

Purpose:
    Exchange authorization codes and tokens with the enterprise identity provider.

Usage:
    from app.api.routers import routes_auth_sso
    app.include_router(routes_auth_sso.router)

Key Sections:
    - router: exposes login redirect and callback endpoints.
    - Helpers: delegate token verification to the auth.sso module.
"""
from fastapi import APIRouter, Request, Depends
from starlette.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.sso import oauth
from app.db.session import SessionLocal
from app.models.users import User
from app.admin.user_tools import create_user
from jose import jwt
import os
from datetime import datetime, timedelta
from app.settings import settings
from app.db.session import get_db

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")  # fallback for safety

router = APIRouter(tags=["auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/login")
async def login(request: Request):
    redirect_uri = request.url_for("auth_callback")
    return await oauth.enterprise_sso.authorize_redirect(request, redirect_uri)

async def fake_login_redirect():
    # Hardcoded fake user for testing
    token = create_login_token(
        user_email="justin.little@nyulangone.org",
        name="Justin Little",
        role="admin"
    )
    #return RedirectResponse(url=f"http://localhost:8501/dashboard?token={token}")
    return RedirectResponse(url=f"http://localhost:8501/?token={token}")

@router.get("/auth/callback")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    token = await oauth.enterprise_sso.authorize_access_token(request)
    user_info = await oauth.enterprise_sso.parse_id_token(request, token)

    email = user_info["email"]
    name = user_info.get("name")
    subject = user_info["sub"]

    user = db.query(User).filter_by(email=email).first()
    if not user:
        user = create_user(db, email=email, name=name, role="user")
    
    user.sso_provider = "enterprise"
    user.sso_subject = subject
    db.commit()

    login_token = create_login_token(user.email, user.name, user.role)
    # Store in session (or issue token, if using JWT)
    return RedirectResponse(url=f"http://localhost:8501/?token={login_token}")
    #return RedirectResponse(url="/dashboard")

def create_login_token(user_email: str, name: str, role: str):
    payload = {
        "sub": user_email,
        "name": name,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=2)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)








