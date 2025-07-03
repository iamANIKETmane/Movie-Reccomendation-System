# app/models/user.py

from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from app.models import Base
import uuid

class User(Base):
    __tablename__ = 'users'
   #__disable_id__ = True  # Disable inherited 'id' column from Base    

    #user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum('Admin', 'Researcher', 'Viewer', name='user_roles'))

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "user"
    }