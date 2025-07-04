class LocationBase(BaseModel):
    name: str
    location_type: str
    address: Optional[str] = None
    contact_info: Optional[str] = None
    project_type: Optional[str] = None

class LocationCreate(LocationBase):
    pass

class Location(LocationBase):
    id: UUID
    class Config:
        from_attributes = True
