"""Models capturing requests made against stored samples."""

import enum

from sqlalchemy import Column, Date, DateTime, Enum, String, func

from . import Base


class RequestStatus(str, enum.Enum):
    """Enumerated states a sample request can occupy."""

    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class Request(Base):
    """Details a reservation or request window for a particular sample."""

    __tablename__ = "sample_requests"

    id = Column(String, primary_key=True, index=True)
    project = Column(String, nullable=False)
    sample_id = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
