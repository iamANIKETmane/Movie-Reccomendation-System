# Sample Tracking Backend

This backend system is built using **FastAPI**, **PostgreSQL**, **SQLAlchemy**, **Alembic**, **Redis**, and **Celery**, providing a scalable and extensible infrastructure for tracking biological or experimental samples.

---

## Core Components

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

### 4. FastAPI
RESTful API server that connects routes to your SQL database using dependency-injected sessions.

### 5. Celery + Redis
Allows for background processing tasks (e.g., syncing data with external tools like Benchling).

---

## API Database Integration

1. SQLAlchemy connects via the `DATABASE_URL` in `.env`.
2. Alembic uses this URL to generate and apply schema changes.
3. FastAPI routes call SQLAlchemy through a `get_db()` dependency defined in `app/dependencies.py`.
4. Each API route can access the database session via:
```python
def endpoint(db: Session = Depends(get_db)):
    ...
```

---

## Running with Docker Compose

The repository ships with a `docker-compose.yml` that starts the API, PostgreSQL, Redis, Celery worker, and Metabase. Container-specific overrides such as `POSTGRES_HOST=db` live in `docker.env` (copy `docker.env.example` to `docker.env`); the compose file loads both `.env` and `docker.env` so you can safely share credentials while keeping Docker-only settings separate.

Python dependencies are organized under the `requirements/` folder:

- `requirements/base.txt`: core runtime deps shared by all environments
- `requirements/docker.txt`: Docker image runtime deps (includes `-r base.txt`)
- `requirements/dev.txt`: developer tooling (kept out of the Docker image)

### Prerequisites
- Docker Desktop / Docker Engine 20+
- Docker Compose v1.29+ (Compose V2 bundled with recent Docker Desktop works as well)

### First-time startup
```
# Build images and start the stack
docker-compose up --build

# Apply database migrations once the containers report healthy
docker-compose exec web alembic upgrade head
```

Afterwards the API is available at <http://localhost:8000>, interactive docs at <http://localhost:8000/docs>, and Metabase at <http://localhost:3000>.

The Streamlit dashboard runs at <http://localhost:8501> (service `streamlit`).

### Useful commands
- Tail API logs: `docker-compose logs -f web`
- Tail Streamlit logs: `docker-compose logs -f streamlit`
- Open a psql shell: `docker-compose exec db psql -U $POSTGRES_USER -d $POSTGRES_DB`
- Recreate everything from scratch: `docker-compose down -v && docker-compose up --build`

### Database migrations and seed data
- Apply migrations: `docker-compose exec web alembic upgrade head`
- Seed sample data: `docker-compose exec web python scripts/seed_data.py`

## Structure

- `app/` — FastAPI application, models, schemas, and routers
- `dashboard_streamlit/` — Streamlit UI and helper modules
- `alembic/` — Database migrations
- `deploy/` — Nginx config, EC2 bootstrap script, systemd unit
- `requirements/` — Python dependency sets (`base`, `docker`, `dev`)
- `scripts/` — Operational utilities (e.g., `seed_data.py`, `check_base_metadata.py`)
- `examples/data/` — Example spreadsheets for import testing
- `docs/` — Documentation (e.g., `RESET_DATABASE.md`, resources)

## Production (EC2) Quickstart

- Prepare instance (Ubuntu 22.04 or Amazon Linux 2023):
  - Copy `deploy/ec2_bootstrap.sh` to the instance and run `sudo bash deploy/ec2_bootstrap.sh`.
- Copy this repo to `/opt/sampledatabase` on the instance and configure env:
  - Edit `.env` and `docker.env` (set `DEV_MODE=false`, `FRONTEND_URL` to your domain, DB/Redis creds).
- Start with production overrides (adds nginx, no live reload):
  - `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`
- Optional: enable systemd unit for auto-start on boot:
  - `sudo cp deploy/sampledatabase.service /etc/systemd/system/`
  - `sudo systemctl daemon-reload && sudo systemctl enable --now sampledatabase`

Notes
- The `docker-compose.prod.yml` exposes only port 80 (nginx). Add TLS by mounting certs and enabling the 443 mapping in that file, or terminate TLS at an AWS ALB and forward to port 80.
- Celery runs as a non-root user to avoid security warnings.

## Apptainer/Singularity

You can run the API, Streamlit UI, and Celery worker with Apptainer (Singularity) using a single image that exposes multiple apps.

Build the image (creates `sampledatabase.sif`):

```
apptainer build sampledatabase.sif singularity/Singularity.def
```

Set environment (adjust for your DB/Redis/SSO):

```
export DEV_MODE=false
export API_BASE=http://127.0.0.1:8000
export FRONTEND_URL=http://127.0.0.1:8501
# export POSTGRES_USER=...
# export POSTGRES_PASSWORD=...
# export POSTGRES_HOST=...
# export POSTGRES_PORT=5432
# export POSTGRES_DB=...
# export REDIS_URL=redis://localhost:6379/0
```

Run services (in separate terminals):

- API: `apptainer run --app web sampledatabase.sif`
- Streamlit: `apptainer run --app streamlit sampledatabase.sif`
- Celery: `apptainer run --app celery sampledatabase.sif`

Notes
- Apptainer uses the host network by default; services bind directly to the host.
- For HPC, check your cluster policy on listening services and open ports.
- Databases and Redis are not bundled; point to managed/cluster services via env vars.

---

## Help Route

You can also visit `/help` while the app is running to get this information dynamically:
```
http://localhost:8000/help
```
