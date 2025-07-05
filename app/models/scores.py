# app/models/scores.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid

class Score(Base):
    __tablename__ = 'scores'
    #__disable_id__ = True  # Disable inherited 'id' column from Base    

    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.id'), nullable=False)

    time_to_sample = Column(Integer)
    preciousness = Column(Integer)
    priority_level = Column(Integer)
    tissue_quality = Column(Integer)
    processing_compatibility = Column(Integer)
    metadata_completeness = Column(Integer)
    downstream_impact = Column(Integer)
    cost_to_run = Column(Integer)
    recommendation = Column(Enum('Yes', 'No', 'Review', name='recommendation_statuses'))
    previous_failures = Column(Integer)
    weighted_score = Column(Float)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "score"
    }