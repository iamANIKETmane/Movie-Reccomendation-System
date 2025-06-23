# -----------------------------
# app/api/routes_admin.py
# -----------------------------
# ADMIN ROUTE USAGE:
# Use this endpoint to check if the database is reachable:
#   GET /admin/db-status
#
# Returns:
#   {"status": "ok", "message": "Database connection successful"}
#
# In case of failure:
#   HTTP 500 with error detail
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db
from fastapi import HTTPException, Request
import logging

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/db-status")
# Requires authentication in real deployment
# Can be wrapped with Depends(get_current_admin_user) in production
def db_status(db: Session = Depends(get_db)):
    try:
        # Simple query to verify DB connection
        db.execute("SELECT 1")
        logging.info("DB connection successful from admin route")
        return {"status": "ok", "message": "Database connection successful"}
    except Exception as e:
        logging.error(f"DB connection failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Database connection failed")