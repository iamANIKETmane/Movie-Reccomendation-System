"""FastAPI routes serving Requests operations.

Purpose:
    Group HTTP endpoints for managing Requests data under a shared prefix.

Usage:
    from app.api.routers import routes_requests
    app.include_router(routes_requests.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.requests import Request
from app.schemas.requests import RequestCreate

router = APIRouter()

@router.post("/sample-requests")
def create_sample_request(req: RequestCreate, db: Session = Depends(get_db)):
    try:
        new_req = Request(**req.dict())
        db.add(new_req)
        db.commit()
        db.refresh(new_req)
        return {"status": "success", "id": new_req.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))






