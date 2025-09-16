"""SQLAlchemy model for authenticated users."""

import uuid

from sqlalchemy import Boolean, Column, Enum, String
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class User(Base):
    """Store application user profiles and SSO metadata."""

    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum("Admin", "Researcher", "Viewer", name="user_roles"))

    sso_provider = Column(String, nullable=True)
    sso_subject = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "user",
    }
