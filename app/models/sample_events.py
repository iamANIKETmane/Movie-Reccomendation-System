"""Event-sourced history for samples and aliquots."""

from sqlalchemy import Column, CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy import text

from . import Base


class SampleEvent(Base):
    __tablename__ = "sample_events"

    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id", ondelete="CASCADE"), index=True, nullable=True)
    aliquot_id = Column(UUID(as_uuid=True), ForeignKey("aliquots.id", ondelete="CASCADE"), index=True, nullable=True)

    event_type = Column(String(32), index=True, nullable=False)
    occurred_at = Column(DateTime(timezone=True), server_default=text("now()"), nullable=False)
    by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    payload = Column(JSONB, nullable=False, server_default=text("'{}'::jsonb"))

    __table_args__ = (
        CheckConstraint(
            "sample_id IS NOT NULL OR aliquot_id IS NOT NULL",
            name="chk_event_target",
        ),
    )

