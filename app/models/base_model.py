"""Shared SQLAlchemy base mixin defining common audit columns.

Purpose:
    Supply id/timestamp/user tracking fields that all domain models inherit.

Usage:
    from app.models.base_model import BaseModel
    class Sample(BaseModel, Base):
        ...

Key Sections:
    - BaseModel: declared_attr definitions for core metadata columns.
"""

import datetime
import uuid

from sqlalchemy import Column, TIMESTAMP, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import declarative_base


class BaseModel:
    """Mixin providing soft-delete flag and created/updated metadata."""

    is_deleted = Column(Boolean, default=False)

    @declared_attr
    def id(cls):
        return Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    @declared_attr
    def created_at(cls):
        return Column(TIMESTAMP, default=datetime.datetime.utcnow)

    @declared_attr
    def updated_at(cls):
        return Column(
            TIMESTAMP,
            default=datetime.datetime.utcnow,
            onupdate=datetime.datetime.utcnow,
        )

    @declared_attr
    def created_by(cls):
        return Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    @declared_attr
    def updated_by(cls):
        return Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    def as_dict(self):
        """Return a dictionary representation of the model instance."""
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<{self.__class__.__name__}>"


# BaseModel serves as a base class for all models in the application.
# Base = declarative_base(cls=BaseModel)
