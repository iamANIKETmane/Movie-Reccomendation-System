"""SQLAlchemy model describing project-related supporting documents."""

import uuid

from sqlalchemy import Column, DateTime, String, func

from . import Base


class Document(Base):
    """Link metadata for external documents associated with a project."""

    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    project = Column(String, nullable=False, index=True)
    link = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
