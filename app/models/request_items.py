"""Line items for sample requests, at the aliquot level."""

from sqlalchemy import Column, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class RequestItem(Base):
    __tablename__ = "request_items"

    # Requests table uses string PK in current codebase
    request_id = Column(String, ForeignKey("sample_requests.id", ondelete="CASCADE"), index=True, nullable=False)
    aliquot_id = Column(UUID(as_uuid=True), ForeignKey("aliquots.id", ondelete="RESTRICT"), index=True, nullable=False)

    quantity = Column(Float, nullable=True)
    units = Column(String(16), nullable=True)
    status = Column(String(16), nullable=True, default="pending")

    __table_args__ = (UniqueConstraint("request_id", "aliquot_id", name="uq_request_item"),)

