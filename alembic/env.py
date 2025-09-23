"""Alembic environment configuration for SampleDatabase migrations.

Purpose:
    Provide Alembic with access to the project metadata so schema revisions
    can be generated and applied in both offline and online modes.

Usage:
    alembic revision --autogenerate -m "..."
    alembic upgrade head

Key Sections:
    - target_metadata: exposes SQLAlchemy models for autogeneration.
    - run_migrations_offline/run_migrations_online: execution strategies.
"""
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import sys
from pathlib import Path

# Ensure the project root is on sys.path so "app" can be imported when the
# migration environment is executed from the Alembic directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.models import Base
from app.settings import settings

# Alembic Config object
config = context.config
fileConfig(config.config_file_name)

# Always take the URL from our unified settings (env-driven). This overrides
# any value in alembic.ini so docker-compose (.env + docker.env) works out of the box.
config.set_main_option("sqlalchemy.url", settings.SQLALCHEMY_DATABASE_URI)

target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()
        
def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
