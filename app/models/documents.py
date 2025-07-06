from sqlalchemy import Column, String, DateTime, func
from . import Base

class LinkedDocument(Base):
    __tablename__ = "linked_documents"

    id = Column(String, primary_key=True, index=True)
    project = Column(String, nullable=False, index=True)
    link = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
