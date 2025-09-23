"""Experiment model linking external systems to samples (e.g., Benchling).

Tracks experiment records associated with a logical sample and carries
external identifiers such as a Benchling ID.
"""

from sqlalchemy import Column, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class Experiment(Base):
    __tablename__ = "experiments"

    # Link to the canonical Sample primary key
    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id", ondelete="RESTRICT"), index=True, nullable=False)

    name = Column(String(255), nullable=True)
    benchling_id = Column(String(128), index=True, nullable=True)
    description = Column(Text, nullable=True)
    run_at = Column(DateTime(timezone=True), server_default=func.now())

