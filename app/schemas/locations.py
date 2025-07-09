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
