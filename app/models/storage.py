"""Inventory storage hierarchy and positions, with movement tracking."""

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class StorageUnit(Base):
    __tablename__ = "storage_units"

    parent_id = Column(UUID(as_uuid=True), ForeignKey("storage_units.id", ondelete="CASCADE"), nullable=True, index=True)
    name = Column(String(128), nullable=False)
    kind = Column(String(32), nullable=False)  # building/room/freezer/shelf/rack/box
    temp_c = Column(Float, nullable=True)


class StoragePosition(Base):
    __tablename__ = "storage_positions"

    unit_id = Column(UUID(as_uuid=True), ForeignKey("storage_units.id", ondelete="CASCADE"), index=True, nullable=False)
    row = Column(Integer, nullable=False)
    col = Column(Integer, nullable=False)

    __table_args__ = (UniqueConstraint("unit_id", "row", "col", name="uq_position_unique"),)


class Movement(Base):
    __tablename__ = "movements"

    aliquot_id = Column(UUID(as_uuid=True), ForeignKey("aliquots.id", ondelete="CASCADE"), index=True, nullable=False)
    from_position_id = Column(UUID(as_uuid=True), ForeignKey("storage_positions.id", ondelete="SET NULL"), nullable=True)
    to_position_id = Column(UUID(as_uuid=True), ForeignKey("storage_positions.id", ondelete="SET NULL"), nullable=True)
    moved_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

