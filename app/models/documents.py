from sqlalchemy import Column, String, DateTime, func
from . import Base
import uuid

class Document(Base):
    __tablename__ = "documents"

    # Use a UUID string for the primary key.  Providing a default
    # function ensures that SQLAlchemy assigns a unique ID if one is
    # not provided when the record is created.  Without a default this
    # column would default to NULL, which is invalid for a primary key.
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    project = Column(String, nullable=False, index=True)
    link = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
