"""Quality control runs and results attached to samples/aliquots."""

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy import func

from . import Base


class QcRun(Base):
    __tablename__ = "qc_runs"

    protocol = Column(String(128), nullable=True)
    instrument = Column(String(128), nullable=True)
    run_at = Column(DateTime(timezone=True), server_default=func.now())
    run_metadata = Column(JSONB, nullable=True)


class QcResult(Base):
    __tablename__ = "qc_results"

    qc_run_id = Column(UUID(as_uuid=True), ForeignKey("qc_runs.id", ondelete="CASCADE"), index=True, nullable=False)
    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id", ondelete="SET NULL"), index=True, nullable=True)
    aliquot_id = Column(UUID(as_uuid=True), ForeignKey("aliquots.id", ondelete="SET NULL"), index=True, nullable=True)

    metric = Column(String(64), nullable=False)
    value = Column(Float, nullable=True)
    units = Column(String(32), nullable=True)
    passed = Column(Boolean, nullable=True)
    notes = Column(Text, nullable=True)
    extra = Column(JSONB, nullable=True)
