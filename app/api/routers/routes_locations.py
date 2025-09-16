"""FastAPI routes serving Locations operations.

Purpose:
    Group HTTP endpoints for managing Locations data under a shared prefix.

Usage:
    from app.api.routers import routes_locations
    app.include_router(routes_locations.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
# app/api/routes_locations.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.locations import Location
from app import crud
from app.db.session import get_db
from typing import List
import uuid
from app.schemas.locations import Location, LocationCreate

router = APIRouter(prefix="/locations", tags=["locations"])

@router.get("/", response_model=List[Location])
def list_locations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_locations(db, skip=skip, limit=limit)

@router.get("/{location_id}", response_model=Location)
def read_location(location_id: uuid.UUID, db: Session = Depends(get_db)):
    location = crud.get_location(db, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location

@router.post("/", response_model=Location)
def create_location(location:LocationCreate, db: Session = Depends(get_db)):
    return crud.create_location(db, location)

@router.delete("/{location_id}", response_model=Location)
def delete_location(location_id: uuid.UUID, db: Session = Depends(get_db)):
    location = crud.delete_location(db, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location






