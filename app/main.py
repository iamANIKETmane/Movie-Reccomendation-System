"""FastAPI application factory for the Sample Tracking API."""

from fastapi import FastAPI

from app.api.routers import router

app = FastAPI(title="Sample Tracking System", version="1.0")
app.include_router(router)


@app.get("/help", tags=["meta"])
def help_info() -> dict:
    """Return quick-start commands for developers interacting with the API."""
    return {
        "docker_compose": "docker-compose up --build",
        "alembic": [
            "docker-compose exec web alembic revision --autogenerate -m 'initial'",
            "docker-compose exec web alembic upgrade head",
        ],
        "docs_url": "http://localhost:8000/docs",
        "example_task_call": "from app.background import example_task; example_task.delay('run this')",
    }


@app.get("/")
def read_root() -> dict:
    """Provide a simple heartbeat message for the API root."""
    return {"message": "Welcome to the Sample Tracking API"}
