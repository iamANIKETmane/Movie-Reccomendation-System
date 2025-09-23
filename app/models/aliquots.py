"""Aliquots represent physical portions of a sample stored in containers."""

from sqlalchemy import Column, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class Aliquot(Base):
    __tablename__ = "aliquots"

    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id", ondelete="RESTRICT"), index=True, nullable=False)
    container_id = Column(UUID(as_uuid=True), ForeignKey("containers.id", ondelete="SET NULL"), index=True, nullable=True)

    volume = Column(Float, nullable=True)
    volume_units = Column(String(16), nullable=True)
    concentration = Column(Float, nullable=True)
    concentration_units = Column(String(16), nullable=True)
    status = Column(String(32), nullable=True)  # available, reserved, spent

