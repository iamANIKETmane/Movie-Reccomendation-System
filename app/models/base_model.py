#Other models inheret some basic fielfs from BaseModel, such as id, created_at, updated_at, created_by, and updated_by.
# This BaseModel can be used as a base class for other models in the application.

from sqlalchemy import Column, TIMESTAMP, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import declarative_base
import uuid
import datetime

class BaseModel:
    is_deleted = Column(Boolean, default=False)

    @declared_attr
    def id(cls):
        if getattr(cls, '__disable_id__', False):
            return None
        return Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    @declared_attr
    def created_at(cls):
        return Column(TIMESTAMP, default=datetime.datetime.utcnow)

    @declared_attr
    def updated_at(cls):
        return Column(TIMESTAMP, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    @declared_attr
    def created_by(cls):
        return Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)

    @declared_attr
    def updated_by(cls):
        return Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

    def __repr__(self):
        return f"<{self.__class__.__name__}>"

# BaseModel serves as a base class for all models in the application.
Base = declarative_base(cls=BaseModel)