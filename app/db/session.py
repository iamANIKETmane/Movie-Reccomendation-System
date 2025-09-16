"""SQLAlchemy session setup shared across FastAPI dependencies.

Purpose:
    Initialize the engine and provide a dependency-compatible session
    generator for request handlers.

Usage:
    from app.db.session import get_db
    def endpoint(db: Session = Depends(get_db)):
        ...

Key Sections:
    - engine: SQLAlchemy Engine built from settings.SQLALCHEMY_DATABASE_URI.
    - SessionLocal: configured session factory without autocommit/autoflush.
    - get_db: FastAPI dependency yielding a scoped session.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.settings import settings

engine = create_engine(settings.SQLALCHEMY_DATABASE_URI)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
