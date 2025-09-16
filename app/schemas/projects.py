"""Pydantic schema models for Project payloads.

Purpose:
    Validate request and response bodies associated with Project resources.

Usage:
    from app.schemas.projects import Project

Key Sections:
    - Project: data structure and field validation rules.
"""
# app/schemas/projects.py
from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ProjectBase(BaseModel):
    
    project_id: UUID
    project_name: str
    project_type: Optional[str] = None  # Assuming project_type is a string
    description: Optional[str] = None
    created_at: Optional[str] = None  # Use str for datetime representation
    
    #to get from users model
    owner_id: Optional[UUID] = None  # Assuming owner_id is a UUID


class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: UUID
    project_id: UUID  # if you use a public-facing one
    class Config:
        from_attributes = True






