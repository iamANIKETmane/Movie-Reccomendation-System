"""Pydantic schemas for Sample and Aliquot events."""

from typing import Optional, Any, Dict
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel


class SampleEventBase(BaseModel):
    sample_id: Optional[UUID] = None
    aliquot_id: Optional[UUID] = None
    event_type: str
    occurred_at: Optional[datetime] = None
    by_user_id: Optional[UUID] = None
    payload: Dict[str, Any] = {}


class SampleEventCreate(SampleEventBase):
    pass


class SampleEvent(SampleEventBase):
    id: UUID

    class Config:
        from_attributes = True

