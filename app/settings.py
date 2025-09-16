"""Centralized project configuration loaded from environment variables.

Purpose:
    Offer a single source of truth for secrets, database URIs, and external
    service endpoints used by both the FastAPI backend and Streamlit frontend.

Usage:
    from app.settings import settings
    db_url = settings.SQLALCHEMY_DATABASE_URI

Key Sections:
    - load_dotenv(): reads .env files for local development convenience.
    - Settings: groups related configuration fields by subsystem.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Lightweight settings container with domain-specific configuration groups."""

    # --- Security ---
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    # --- Determine context (local dev vs Docker) ---
    USE_DOCKER_DB = os.getenv("USE_DOCKER_DB", "false").lower() == "true"

    # --- Database credentials ---
    POSTGRES_USER = os.getenv("POSTGRES_USER") or os.getenv("DB_USER")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD") or os.getenv("DB_PASSWORD")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST") or os.getenv("DB_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT") or os.getenv("DB_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB") or os.getenv("DB_NAME")

    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

    # --- Streamlit / App URLs ---
    API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8501")
    SSO_LOGIN_URL = os.getenv("SSO_LOGIN_URL", f"{API_BASE}/login")

    # --- Redis / Celery ---
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", REDIS_URL)
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", REDIS_URL)

    # --- OpenAI ---
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_ORG_ID = os.getenv("OPENAI_ORG_ID")

    # --- AWS S3 ---
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_S3_BUCKET_NAME = os.getenv("AWS_S3_BUCKET_NAME")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

    # --- Microsoft SSO (Azure / SharePoint) ---
    AZURE_TENANT_ID = os.getenv("AZURE_TENANT_ID")
    AZURE_CLIENT_ID = os.getenv("AZURE_CLIENT_ID")
    AZURE_CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET")
    AZURE_REDIRECT_URI = os.getenv("AZURE_REDIRECT_URI")
    AZURE_AUTHORITY = f"https://login.microsoftonline.com/{AZURE_TENANT_ID}"
    AZURE_SCOPES = os.getenv("AZURE_SCOPES", "openid profile email offline_access").split()

    # --- Email Alerts ---
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.example.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@example.com")
    EMAIL_TO = os.getenv("EMAIL_TO", "").split(",")  # comma-separated list

    # --- Env ---
    ENV = os.getenv("ENV", "development")
    DEBUG = os.getenv("DEBUG", "true").lower() == "true"
    DEV_MODE = os.getenv("DEV_MODE", "true").lower() == "true"


settings = Settings()
