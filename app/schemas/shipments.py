from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import date

class ShipmentBase(BaseModel):
    from_location: UUID
    to_location: UUID
    ship_date: Optional[date] = None
    arrival_date: Optional[date] = None
    tracking_number: Optional[str] = None
    carrier: Optional[str] = None
    status: Optional[str] = None
    
    #To get from samples model
    sample_id: UUID

    #to get from project model
    project_type: Optional[str] = None

class ShipmentCreate(ShipmentBase):
    pass

class Shipment(ShipmentBase):
    id: UUID
    class Config:
        from_attributes = True
