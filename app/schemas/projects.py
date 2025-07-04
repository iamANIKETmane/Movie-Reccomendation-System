# app/schemas/projects.py

from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ProjectBase(BaseModel):
    project_name: str
    description: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: UUID
    project_id: UUID  # if you use a public-facing one
    class Config:
        orm_mode = True
