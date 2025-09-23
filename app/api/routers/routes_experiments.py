"""Endpoints for experiments linked to samples."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.session import get_db
from app import crud
from app.schemas.experiments import Experiment, ExperimentCreate


router = APIRouter(prefix="/experiments", tags=["experiments"])


@router.get("/", response_model=List[Experiment])
def list_experiments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_experiments(db, skip, limit)


@router.post("/", response_model=Experiment)
def create_experiment(payload: ExperimentCreate, db: Session = Depends(get_db)):
    return crud.create_experiment(db, payload)


@router.get("/{experiment_id}", response_model=Experiment)
def read_experiment(experiment_id: UUID, db: Session = Depends(get_db)):
    obj = crud.get_experiment(db, experiment_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return obj

