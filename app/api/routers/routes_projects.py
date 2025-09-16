"""FastAPI routes serving Projects operations.

Purpose:
    Group HTTP endpoints for managing Projects data under a shared prefix.

Usage:
    from app.api.routers import routes_projects
    app.include_router(routes_projects.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
# -----------------------------
# app/api/routes_projects.py
# -----------------------------
# PROJECT ROUTE USAGE:
# To manage projects:
#   GET /projects/ - list all projects
#   POST /projects/ - create a new project
#
# Example POST body:
#   {
#     "project_name": "Brain Tissue Study",
#     "description": "Tracking samples for region-specific EM analysis",
#     "owner_id": "<user_uuid>"
#   }
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.schemas.projects import Project, ProjectCreate
from app import crud
from app.db.session import get_db
from typing import List

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/", response_model=List[Project])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Project).offset(skip).limit(limit).all()

@router.post("/", response_model=Project)
def create_project(project:ProjectCreate, db: Session = Depends(get_db)):
    db_project = crud.create_project(db, project)
    return db_project






