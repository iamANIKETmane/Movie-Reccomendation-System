# -----------------------------
# Dockerfile
# -----------------------------
# This Dockerfile builds the FastAPI app with support for:
# - PostgreSQL (via SQLAlchemy)
# - Redis + Celery background workers
# - Alembic for database migrations
# - OAuth2 & JWT authentication
#
# USAGE EXAMPLES:
# To start the app and its services:
#   docker-compose up --build
#
# To run Alembic migrations:
#   docker-compose exec web alembic revision --autogenerate -m "initial"
#   docker-compose exec web alembic upgrade head
#
# To access the app in your browser:
#   http://localhost:8000/docs
#
# To start a background task (e.g., in app/background.py):
#   from app.background import example_task
#   example_task.delay("run this")
#
# To customize your database:
#   edit .env DATABASE_URL and docker-compose.yml db section
#
# HELP METHOD:
# In main.py, use `help_info()` to print this guide at runtime.

FROM python:3.11-slim

WORKDIR /app

# Install Python deps from requirements folder (Docker runtime set)
COPY requirements ./requirements
RUN pip install --no-cache-dir -r requirements/docker.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
