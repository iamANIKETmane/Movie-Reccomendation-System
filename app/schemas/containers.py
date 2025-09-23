"""Pydantic schemas for physical Containers."""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ContainerBase(BaseModel):
    kind: str
    barcode: Optional[str] = None
    capacity: Optional[str] = None
    material: Optional[str] = None


class ContainerCreate(ContainerBase):
    pass


class Container(ContainerBase):
    id: UUID

    class Config:
        from_attributes = True

