
# Sample Tracking Backend

This backend system is built using **FastAPI**, **PostgreSQL**, **SQLAlchemy**, **Alembic**, **Redis**, and **Celery**, providing a scalable and extensible infrastructure for tracking biological or experimental samples.

---

## 🧱 Core Components

### 1. PostgreSQL
Your relational database to store all sample data. Defined via SQLAlchemy models.

**Connection**: Set in `.env` as:
```
DATABASE_URL=postgresql://sample_user:sample_password@db:5432/sampledb
```

### 2. SQLAlchemy
Defines your models and interacts with the PostgreSQL database.

### 3. Alembic
Used for version-controlled database migrations.

**Commands**:
```bash
docker-compose exec web alembic revision --autogenerate -m "initial"
docker-compose exec web alembic upgrade head
```

### 4. FastAPI
RESTful API server that connects routes to your SQL database using dependency-injected sessions.

### 5. Celery + Redis
Allows for background processing tasks (e.g., syncing data with external tools like Benchling).

---

## 📦 Usage Instructions

### Start all services
```bash
docker-compose up --build
```

### Access API documentation
Open your browser to:
```
http://localhost:8000/docs
```

### Start a background task
```python
from app.background import example_task
example_task.delay("run this")
```

---

## 🛠 API Database Integration

1. SQLAlchemy connects via the `DATABASE_URL` in `.env`.
2. Alembic uses this URL to generate and apply schema changes.
3. FastAPI routes call SQLAlchemy through a `get_db()` dependency defined in `app/dependencies.py`.
4. Each API route can access the database session via:
```python
def endpoint(db: Session = Depends(get_db)):
    ...
```

---

## 🔗 Help Route

You can also visit `/help` while the app is running to get this information dynamically:
```
http://localhost:8000/help
```
