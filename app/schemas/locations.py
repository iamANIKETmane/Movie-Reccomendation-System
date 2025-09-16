"""Pydantic schema models for Location payloads.

Purpose:
    Validate request and response bodies associated with Location resources.

Usage:
    from app.schemas.locations import Location

Key Sections:
    - Location: data structure and field validation rules.
"""
from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class LocationBase(BaseModel):
    location_id: Optional[UUID] = None
    name: str
    location_type: str
    address: Optional[str] = None
    contact_info: Optional[str] = None

    #to get from project model
    project_type: Optional[str] = None

class LocationCreate(LocationBase):
    pass

class Location(LocationBase):
    id: UUID
    class Config:
        from_attributes = True






