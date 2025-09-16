"""FastAPI routes serving Scores operations.

Purpose:
    Group HTTP endpoints for managing Scores data under a shared prefix.

Usage:
    from app.api.routers import routes_scores
    app.include_router(routes_scores.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
# app/api/routes_scores.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, schemas
from app.schemas.scores import Score,ScoreCreate
from app.db.session import get_db
from typing import List
import uuid

#  Direct schema imports from split files
from app.schemas.scores import Score, ScoreCreate
from app.crud import get_score, create_score, delete_score # 

router = APIRouter(prefix="/scores", tags=["scores"])

@router.get("/", response_model=List[Score])
def list_scores(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_scores(db, skip=skip, limit=limit)

@router.get("/{score_id}", response_model=Score)
def read_score(score_id: uuid.UUID, db: Session = Depends(get_db)):
    location = crud.get_scores(db, score_id)
    if not location:
        raise HTTPException(status_code=404, detail="Score not found")
    return location

@router.post("/", response_model=Score)
def create_score(location: ScoreCreate, db: Session = Depends(get_db)):
    return crud.create_score(db, location)

@router.delete("/{score_id}", response_model=Score)
def delete_location(score_id: uuid.UUID, db: Session = Depends(get_db)):
    location = crud.delete_location(db, score_id)
    if not location:
        raise HTTPException(status_code=404, detail="Score not found")
    return location






