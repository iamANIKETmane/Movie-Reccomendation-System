"""SQLAlchemy model representing a tracked biological sample."""

import uuid

from sqlalchemy import Column, Date, Enum, Float, ForeignKey, Integer, String, Text, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class Sample(Base):
    """Capture metadata, provenance, and storage details for a sample."""

    __tablename__ = "samples"

    sample_name = Column(String, nullable=False)
    sample_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    sample_id = Column(String, nullable=False, unique=True)
    sample_type = Column(String, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id"))
    project_name = Column(String, nullable=False)
    study = Column(String, nullable=True)
    study_id = Column(String, nullable=True)
    status = Column(Enum("in transit", "stored", "used", "archived", name="sample_statuses"))
    provider = Column(String, nullable=True)
    source = Column(String, nullable=True)
    n_aliquots = Column(Integer, nullable=True)
    timepoint = Column(String, nullable=True)
    transplant_length = Column(String, nullable=True)
    storage_media = Column(String, nullable=True)
    model_org = Column(String, nullable=True)
    organ = Column(String, nullable=True)
    knockout = Column(String, nullable=True)
    product = Column(String, nullable=True)
    breed = Column(String, nullable=True)
    benchling_id = Column(String)
    received_date = Column(Date)
    notes = Column(Text)
    temperature = Column(Float, nullable=True)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.location_id"))
    location = Column(String, nullable=True)
    created_at = Column(TIMESTAMP)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "sample",
    }
