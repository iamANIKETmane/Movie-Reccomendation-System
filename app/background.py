# -----------------------------
# app/background.py
# -----------------------------
# Celery task manager for asynchronous background jobs
# This file configures the Celery app and registers tasks
#
# 🔧 USAGE (TEST INSTRUCTIONS):
# 1. Start the full stack:
#      docker-compose up --build
#
# 2. Open a FastAPI shell in another terminal:
#      docker-compose exec web python
#
# 3. Inside Python shell, run:
#      from app.background import example_task
#      example_task.delay("hello")
#
# 4. Observe logs in the Celery container:
#      [CELERY] Received message: hello
#
# To call the task in code:
#   from app.background import example_task
#   example_task.delay("hello")

import os
from celery import Celery

# Load Redis URL from environment
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create Celery app
celery_app = Celery(
    "sample_tracking",
    broker=REDIS_URL,
    backend=REDIS_URL
)

@celery_app.task(name="example_task")
def example_task(message: str) -> str:
    print(f"[CELERY] Received message: {message}")
    return f"Processed: {message}"

# This file is used by the 'celery' service in docker-compose.yml
# It will run: celery -A app.background worker --loglevel=info