"""Pydantic schemas for Aliquots representing physical portions of Samples."""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class AliquotBase(BaseModel):
    sample_id: UUID
    container_id: Optional[UUID] = None
    volume: Optional[float] = None
    volume_units: Optional[str] = None
    concentration: Optional[float] = None
    concentration_units: Optional[str] = None
    status: Optional[str] = None


class AliquotCreate(AliquotBase):
    pass


class Aliquot(AliquotBase):
    id: UUID

    class Config:
        from_attributes = True

