from sqlalchemy import Column, String, Date, Enum, DateTime, func
from . import Base
import enum

class RequestStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class SampleRequest(Base):
    __tablename__ = "sample_requests"

    id = Column(String, primary_key=True, index=True)
    project = Column(String, nullable=False)
    sample_id = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.pending)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
