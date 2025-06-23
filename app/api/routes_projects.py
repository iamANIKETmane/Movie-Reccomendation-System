# -----------------------------
# app/api/routes_projects.py
# -----------------------------
# PROJECT ROUTE USAGE:
# To manage projects:
#   GET /projects/ — list all projects
#   POST /projects/ — create a new project
#
# Example POST body:
#   {
#     "project_name": "Brain Tissue Study",
#     "description": "Tracking samples for region-specific EM analysis",
#     "owner_id": "<user_uuid>"
#   }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app import schemas, crud
from typing import List

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/", response_model=List[schemas.Project])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(schemas.Project).offset(skip).limit(limit).all()

@router.post("/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    db_project = crud.create_project(db, project)
    return db_project