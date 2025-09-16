"""SQLAlchemy model for research projects tracked in the system."""

import uuid

from sqlalchemy import Column, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class Project(Base):
    """Represents an initiative under which samples are organized."""

    __tablename__ = "projects"

    project_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    project_name = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(TIMESTAMP)
    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "project",
    }
