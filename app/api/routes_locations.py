# app/api/routes_locations.py
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.schemas.locations import Location
from app import crud, schemas
from app.dependencies import get_db
from typing import List
import uuid

# 👇 Direct schema imports from split files
from app.schemas.locations import Location, LocationCreate
from app.crud import get_location, create_location, delete_location # 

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
