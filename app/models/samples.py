# app/models/samples.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid


class Sample(Base):
    __tablename__ = 'samples'
    
    sample_name = Column(String, nullable=False)
    sample_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    sample_type = Column(String, nullable=False)  # e.g., 'blood', 'tissue', etc.
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'))
    project_name = Column(String, nullable=False)  # 'blood', 'tissue', etc.
    study = Column(String, nullable=True)  # optional general field
    study_id = Column(String, nullable=True)  # optional general field
    status = Column(Enum('in transit', 'stored', 'used', 'archived', name='sample_statuses'))
    provider = Column(String, nullable=True)  # optional general field
    source = Column(String, nullable=True)  # optional general field
    n_aliquots = Column(Integer, nullable=True)  # optional general field
    timepoint = Column(String, nullable=True)  # optional general field
    transplant_length = Column(String, nullable=True)  # optional general field
    model_org = Column(String, nullable=True)  # optional general field
    organ = Column(String, nullable=True)  # optional general field
    knockout = Column(String, nullable=True)  # optional general field
    product = Column(String, nullable=True)  # optional general field
    breed = Column(String, nullable=True)  # optional general field
    benchling_id = Column(String)
    received_date = Column(Date)
    notes = Column(Text)
    temperature = Column(Float, nullable=True)  # optional general field
    location_id = Column(UUID(as_uuid=True), ForeignKey('locations.id'))
    location = Column(String, nullable=True)  # optional general field
    created_at = Column(TIMESTAMP)
    
    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "sample"
    }


