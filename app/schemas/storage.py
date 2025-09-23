"""Pydantic schemas for storage units, positions, and movements."""

from typing import Optional
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel


class StorageUnitBase(BaseModel):
    parent_id: Optional[UUID] = None
    name: str
    kind: str
    temp_c: Optional[float] = None


class StorageUnitCreate(StorageUnitBase):
    pass


class StorageUnit(StorageUnitBase):
    id: UUID

    class Config:
        from_attributes = True


class StoragePositionBase(BaseModel):
    unit_id: UUID
    row: int
    col: int


class StoragePositionCreate(StoragePositionBase):
    pass


class StoragePosition(StoragePositionBase):
    id: UUID

    class Config:
        from_attributes = True


class MovementBase(BaseModel):
    aliquot_id: UUID
    from_position_id: Optional[UUID] = None
    to_position_id: Optional[UUID] = None
    by_user_id: Optional[UUID] = None
    moved_at: Optional[datetime] = None


class MovementCreate(MovementBase):
    pass


class Movement(MovementBase):
    id: UUID

    class Config:
        from_attributes = True

