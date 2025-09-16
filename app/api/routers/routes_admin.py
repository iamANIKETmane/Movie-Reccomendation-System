"""Administrative health-check endpoints for operations staff.

Purpose:
    Expose a lightweight status probe that verifies database connectivity.

Usage:
    GET /admin/db-status -> {"status": "ok", "message": "Database connection successful"}

Key Sections:
    - db_status: executes a trivial SELECT to confirm the DB is reachable.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/db-status")
def db_status(db: Session = Depends(get_db)) -> dict:
    """Return success when the database connection responds to SELECT 1."""
    try:
        db.execute("SELECT 1")
        logging.info("DB connection successful from admin route")
        return {"status": "ok", "message": "Database connection successful"}
    except Exception as exc:
        logging.error("DB connection failed: %s", exc)
        raise HTTPException(status_code=500, detail="Database connection failed")
