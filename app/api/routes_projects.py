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
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.models.projects import Project as ProjectModel  # SQLAlchemy model
from app.schemas.projects import Project as ProjectSchema, ProjectCreate  # ✅ Pydantic schemas
from app import crud, schemas
from app.dependencies import get_db
from typing import List
import uuid

# 👇 Direct schema imports from split files
from app.schemas.projects import Project, ProjectCreate
from app.crud import get_project, create_project, delete_project  # 

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/", response_model=List[ProjectSchema])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(ProjectModel).offset(skip).limit(limit).all()

@router.post("/", response_model=ProjectSchema)
def create_project(project:ProjectCreate, db: Session = Depends(get_db)):
    db_project = crud.create_project(db, project)
    return db_project