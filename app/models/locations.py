# app/models/locations.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid

class Location(Base):
    __tablename__ = 'locations'

    location_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    name = Column(String, nullable=False)
    location_type = Column(Enum('Storage', 'Transit', name='location_type'))
    address = Column(Text)
    contact_info = Column(Text)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "location"
    }