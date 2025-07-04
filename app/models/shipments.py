# app/models/shipments.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid

class Shipment(Base):
    __tablename__ = 'shipments'

    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.id'), unique=True)
    from_location = Column(UUID(as_uuid=True))
    to_location = Column(UUID(as_uuid=True))
    ship_date = Column(Date)
    arrival_date = Column(Date)
    tracking_number = Column(String)
    carrier = Column(String)
    status = Column(Enum('pending', 'in transit', 'delivered', 'lost', name='shipment_statuses'))

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "shipment"
    }