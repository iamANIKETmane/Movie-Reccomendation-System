"""One-off helper to recreate database tables from the SQLAlchemy metadata.

Purpose:
    Provide a quick way to sync the database schema when Alembic migrations
    are misaligned during development.

Usage:
    python app/utils/force_table_correction.py
    (Reads connection settings from environment variables.)

Key Sections:
    - DATABASE_URL: built from DB_* environment variables.
    - Base.metadata.create_all: issues CREATE statements for missing tables.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

from app.models import Base

load_dotenv()
DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)


def main() -> None:
    """Connect to the database and create tables defined in Base.metadata."""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    main()
