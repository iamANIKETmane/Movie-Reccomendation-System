"""Celery configuration for asynchronous background tasks.

Purpose:
    Provide a ready-to-run Celery application for executing non-blocking
    jobs triggered by the FastAPI service.

Usage:
    # Start workers (typically via docker-compose):
    celery -A app.background worker --loglevel=info

    # Enqueue the sample task from Python code:
    from app.background import example_task
    example_task.delay("hello")

Key Sections:
    - REDIS_URL: broker/backend configuration pulled from environment variables.
    - celery_app: Celery instance exported for worker processes.
    - example_task: simple echo task used for smoke-testing the setup.
"""

import os

from celery import Celery

# Load Redis connection info; defaults support local docker-compose runs.
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Configure Celery with the shared broker/backend so results are persisted.
celery_app = Celery(
    "sample_tracking",
    broker=REDIS_URL,
    backend=REDIS_URL,
)


@celery_app.task(name="example_task")
def example_task(message: str) -> str:
    """Echo a message, demonstrating how tasks should be structured."""
    print(f"[CELERY] Received message: {message}")
    return f"Processed: {message}"
