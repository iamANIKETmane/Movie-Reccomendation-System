"""FastAPI routes serving Metadata operations.

Purpose:
    Group HTTP endpoints for managing Metadata data under a shared prefix.

Usage:
    from app.api.routers import routes_metadata
    app.include_router(routes_metadata.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, distinct
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.import_registry import import_registry

router = APIRouter()

@router.get("/distinct/{table}/{field}")
def get_distinct_field_values(table: str, field: str, db: Session = Depends(get_db)):
    if table not in import_registry:
        return []
    model = import_registry[table]["model"]
    if not hasattr(model, field):
        return []
    stmt = select(distinct(getattr(model, field))).limit(100)
    return [row[0] for row in db.execute(stmt).all() if row[0] is not None]






