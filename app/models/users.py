# app/models/user.py

from sqlalchemy import Column, String,Boolean, Enum
from sqlalchemy.dialects.postgresql import UUID
#from sqlalchemy.orm import declarative_base
from . import Base
import uuid

class User(Base):
    __tablename__ = 'users'

    user_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum('Admin', 'Researcher', 'Viewer', name='user_roles'))

    # New fields for enterprise login
    sso_provider = Column(String, nullable=True)   # e.g. "okta", "azure"
    sso_subject = Column(String, nullable=True)    # subject identifier from the IdP
    is_active = Column(Boolean, default=True)

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "user"
    }