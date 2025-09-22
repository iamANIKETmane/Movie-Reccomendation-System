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
#from dotenv import load_dotenv
import sys
from pathlib import Path

# Ensure the project root is on sys.path so "app" can be imported when the
# migration environment is executed from the Alembic directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.models import Base

# Load environment variables
#load_dotenv()

# Construct DB URL
#DB_USER = os.getenv("DB_USER")
#DB_PASSWORD = os.getenv("DB_PASSWORD")
#DB_HOST = os.getenv("DB_HOST", "localhost")
#DB_PORT = os.getenv("DB_PORT", "5432")
#DB_NAME = os.getenv("DB_NAME")
#DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Alembic Config object
config = context.config
fileConfig(config.config_file_name)
#config.set_main_option("sqlalchemy.url", DATABASE_URL)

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
