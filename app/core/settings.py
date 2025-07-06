import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # --- Security ---
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    # --- Determine context (local dev vs Docker) ---
    USE_DOCKER_DB = os.getenv("USE_DOCKER_DB", "false").lower() == "true"

    # --- Database credentials (choose from POSTGRES_* or DB_*) ---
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

    # --- Env ---
    ENV = os.getenv("ENV", "development")
    DEBUG = os.getenv("DEBUG", "true").lower() == "true"

settings = Settings()
