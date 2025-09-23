"""Endpoints for QC runs and results."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app import crud
from app.schemas.qc import QcRun, QcRunCreate, QcResult, QcResultCreate


router = APIRouter(prefix="/qc", tags=["qc"])


@router.get("/runs", response_model=List[QcRun])
def list_qc_runs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_qc_runs(db, skip, limit)


@router.post("/runs", response_model=QcRun)
def create_qc_run(payload: QcRunCreate, db: Session = Depends(get_db)):
    return crud.create_qc_run(db, payload)


@router.get("/results", response_model=List[QcResult])
def list_qc_results(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_qc_results(db, skip, limit)


@router.post("/results", response_model=QcResult)
def create_qc_result(payload: QcResultCreate, db: Session = Depends(get_db)):
    return crud.create_qc_result(db, payload)

