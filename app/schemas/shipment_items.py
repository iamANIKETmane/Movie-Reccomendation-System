"""Pydantic schemas for shipment line items."""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ShipmentItemBase(BaseModel):
    shipment_id: UUID
    aliquot_id: UUID
    shipped_qty: Optional[float] = None
    units: Optional[str] = None
    conditions: Optional[str] = None


class ShipmentItemCreate(ShipmentItemBase):
    pass


class ShipmentItem(ShipmentItemBase):
    id: UUID

    class Config:
        from_attributes = True

