# -----------------------------
# app/api/routes_locations.py
# -----------------------------
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.dependencies import get_db
from app import crud
from app.schemas.locations import Location, LocationCreate

router = APIRouter(prefix="/locations", tags=["locations"])

@router.get("/", response_model=List[Location])
def list_locations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_locations(db, skip=skip, limit=limit)

@router.get("/{location_id}", response_model=Location)
def get_location(location_id: UUID, db: Session = Depends(get_db)):
    location = crud.get_location(db, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location

@router.post("/", response_model=Location)
def create_location(location: LocationCreate, db: Session = Depends(get_db)):
    return crud.create_location(db, location)

@router.delete("/{location_id}", response_model=Location)
def delete_location(location_id: UUID, db: Session = Depends(get_db)):
    location = crud.delete_location(db, location_id)
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location
