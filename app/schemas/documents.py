"""Pydantic schema models for Document payloads.

Purpose:
    Validate request and response bodies associated with Document resources.

Usage:
    from app.schemas.documents import Document

Key Sections:
    - Document: data structure and field validation rules.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentBase(BaseModel):
    #to get from project model
    project: str

    associated_samples: Optional[str] = None
    link: str

class DocumentCreate(DocumentBase):
    pass

class DocumentRead(DocumentBase):
    id: str
    created_at: Optional[datetime]

    #model_config = {
    #    "from_attributes": True
    #}
    class Config:
        from_attributes = True
    






