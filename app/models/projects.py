# app/models/projects.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid

class Project(Base):
    __tablename__ = 'projects'

    project_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    project_name = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    created_at = Column(TIMESTAMP)
    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "project"
    }