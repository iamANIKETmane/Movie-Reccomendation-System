"""Inventory endpoints for containers and aliquots (minimal CRUD)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.session import get_db
from app import crud
from app.schemas.containers import Container, ContainerCreate
from app.schemas.aliquots import Aliquot, AliquotCreate


router = APIRouter(prefix="", tags=["inventory"])


# Containers
@router.get("/containers", response_model=List[Container])
def list_containers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_containers(db, skip, limit)


@router.post("/containers", response_model=Container)
def create_container(payload: ContainerCreate, db: Session = Depends(get_db)):
    return crud.create_container(db, payload)


@router.get("/containers/{container_id}", response_model=Container)
def read_container(container_id: UUID, db: Session = Depends(get_db)):
    obj = crud.get_container(db, container_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Container not found")
    return obj


# Aliquots
@router.get("/aliquots", response_model=List[Aliquot])
def list_aliquots(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_aliquots(db, skip, limit)


@router.post("/aliquots", response_model=Aliquot)
def create_aliquot(payload: AliquotCreate, db: Session = Depends(get_db)):
    return crud.create_aliquot(db, payload)


@router.get("/aliquots/{aliquot_id}", response_model=Aliquot)
def read_aliquot(aliquot_id: UUID, db: Session = Depends(get_db)):
    obj = crud.get_aliquot(db, aliquot_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Aliquot not found")
    return obj

