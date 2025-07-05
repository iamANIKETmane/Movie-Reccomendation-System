# app/schemas/projects.py
from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ProjectBase(BaseModel):
    
    project_id: UUID
    project_name: str
    description: Optional[str] = None
    owner_id: Optional[UUID] = None  # Assuming owner_id is a UUID
    created_at: Optional[str] = None  # Use str for datetime representation
    project_type: Optional[str] = None  # Assuming project_type is a string

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: UUID
    project_id: UUID  # if you use a public-facing one
    class Config:
        from_attributes = True
