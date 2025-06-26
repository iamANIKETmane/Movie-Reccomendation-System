# app/models.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from app.models.base_model import BaseModel
import uuid

Base = declarative_base(cls=BaseModel)

class User(Base):
    __tablename__ = 'users'
    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum('Admin', 'Researcher', 'Viewer', name='user_roles'))

class Project(Base):
    __tablename__ = 'projects'
    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_name = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(UUID(as_uuid=True), ForeignKey('users.user_id'))
    created_at = Column(TIMESTAMP)

class Location(Base):
    __tablename__ = 'locations'
    location_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    type = Column(Enum('Storage', 'Transit', name='location_types'))
    address = Column(Text)
    contact_info = Column(Text)

class Sample(Base):
    __tablename__ = 'samples'
    sample_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_name = Column(String, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.project_id'))
    status = Column(Enum('in transit', 'stored', 'used', 'archived', name='sample_statuses'))
    sample_type = Column(String)
    benchling_id = Column(String)
    received_date = Column(Date)
    current_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    notes = Column(Text)
    created_at = Column(TIMESTAMP)

class Shipment(Base):
    __tablename__ = 'shipments'
    shipment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.sample_id'))
    from_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    to_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    ship_date = Column(Date)
    arrival_date = Column(Date)
    tracking_number = Column(String)
    carrier = Column(String)
    status = Column(Enum('pending', 'in transit', 'delivered', 'lost', name='shipment_statuses'))

class Score(Base):
    __tablename__ = 'scores'
    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.sample_id'), primary_key=True)
    time_to_sample = Column(Integer)
    sample_quantity = Column(Integer)
    preciousness = Column(Integer)
    priority_level = Column(Integer)
    tissue_quality = Column(Integer)
    processing_compatibility = Column(Integer)
    metadata_completeness = Column(Integer)
    downstream_impact = Column(Integer)
    cost_to_run = Column(Integer)
    previous_failures = Column(Integer)
    weighted_score = Column(Float)
    recommendation = Column(Enum('Yes', 'No', 'Review', name='recommendation_statuses'))
