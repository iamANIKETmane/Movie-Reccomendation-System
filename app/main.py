# -----------------------------
# app/main.py
# -----------------------------
from fastapi import FastAPI
from app.api.router import router as api_router
from app.api.routes_auth_sso import router as sso_router

app = FastAPI(title="Sample Tracking System", version="1.0")

app.include_router(api_router)
app.include_router(sso_router)

@app.get("/help", tags=["meta"])
def help_info():
    return {
        "docker_compose": "docker-compose up --build",
        "alembic": [
            "docker-compose exec web alembic revision --autogenerate -m 'initial'",
            "docker-compose exec web alembic upgrade head"
        ],
        "docs_url": "http://localhost:8000/docs",
        "example_task_call": "from app.background import example_task; example_task.delay('run this')"
    }

@app.get("/")
def read_root():
    return {"message": "Welcome to the Sample Tracking API"}