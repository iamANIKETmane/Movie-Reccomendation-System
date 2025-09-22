"""SQLAlchemy model capturing scoring attributes for samples."""

from sqlalchemy import Column, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class Score(Base):
    """Store prioritization metrics computed for a sample."""

    __tablename__ = "scores"

    sample_uuid = Column(UUID(as_uuid=True), ForeignKey("samples.sample_uuid"), nullable=False)

    time_to_sample = Column(Integer)
    preciousness = Column(Integer)
    priority_level = Column(Integer)
    tissue_quality = Column(Integer)
    processing_compatibility = Column(Integer)
    metadata_completeness = Column(Integer)
    downstream_impact = Column(Integer)
    cost_to_run = Column(Integer)
    recommendation = Column(Enum("Yes", "No", "Review", name="recommendation_statuses"))
    previous_failures = Column(Integer)
    weighted_score = Column(Float)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "score",
    }
