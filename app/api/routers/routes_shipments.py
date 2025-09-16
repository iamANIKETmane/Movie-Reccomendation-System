"""FastAPI routes serving Shipments operations.

Purpose:
    Group HTTP endpoints for managing Shipments data under a shared prefix.

Usage:
    from app.api.routers import routes_shipments
    app.include_router(routes_shipments.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app import crud
from typing import List
import csv
import io
import uuid

# Direct schema imports from split files
from app.schemas.shipments import Shipment, ShipmentCreate
from app.crud import get_shipment, get_shipments, create_shipment, delete_shipment  # 

# you have a separate CRUD module for shipments, import it here - I DONT YET
router = APIRouter(prefix="/shipments", tags=["shipments"])

@router.get("/", response_model=List[Shipment])
def list_shipments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_shipments(db, skip=skip, limit=limit)

@router.get("/{shipment_id}", response_model=Shipment)
def read_shipment(shipment_id: uuid.UUID, db: Session = Depends(get_db)):
    shipment = crud.get_shipment(db, shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return shipment


@router.post("/", response_model=Shipment)
def create_shipment(shipment:ShipmentCreate, db: Session = Depends(get_db)):
    return crud.create_shipment(db, shipment)


@router.delete("/{shipment_id}", response_model=Shipment)
def delete_shipment(shipment_id: uuid.UUID, db: Session = Depends(get_db)):
    shipment = crud.delete_shipment(db, shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return shipment






