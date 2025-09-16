"""Pydantic schema models for Sample payloads.

Purpose:
    Validate request and response bodies associated with Sample resources.

Usage:
    from app.schemas.samples import Sample

Key Sections:
    - Sample: data structure and field validation rules.
"""
# -----------------------------
# app/samples.py
# -----------------------------
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID,uuid4
from typing import Optional
from datetime import datetime

class SampleBase(BaseModel):
    #sample info
    sample_name: str
    sample_id: UUID = Field(default_factory=uuid4)
    sample_type: str
    study: Optional[str] = None
    study_id: Optional[str] = None
    status: str
    provider: Optional[str] = None
    source: Optional[str] = None
    n_aliquots: Optional[int] = None
    timepoint: Optional[str] = None
    transplant_length: Optional[str] = None
    storage_media: Optional[str] = None
    temperature:Optional[int] = None
    model_org: Optional[str] = None
    organ: Optional[str] = None
    knockout: Optional[str] = None
    product: Optional[str] = None
    breed: Optional[str] = None
    benchling_id: Optional[str] = None
    notes: Optional[str] = None

    #project info, to be inhereted from Project model
    project_id: Optional[UUID]
    project_name: str
   
    #shipping info, to be inhereted from Shippinh model
    received_date: Optional[datetime] = None
    created_at: Optional[datetime] = None

    #location info, to be inhereted from location model
    location_id: Optional[UUID] = None
    location: Optional[str] = None

class SampleCreate(SampleBase):
    pass

class SampleOut(SampleBase):
    id: UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Sample(SampleBase):
    id: UUID
    sample_id: UUID

    class Config:
        from_attributes = True






