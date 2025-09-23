"""Pydantic schemas for request line items."""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class RequestItemBase(BaseModel):
    request_id: str
    aliquot_id: UUID
    quantity: Optional[float] = None
    units: Optional[str] = None
    status: Optional[str] = None


class RequestItemCreate(RequestItemBase):
    pass


class RequestItem(RequestItemBase):
    id: UUID

    class Config:
        from_attributes = True

