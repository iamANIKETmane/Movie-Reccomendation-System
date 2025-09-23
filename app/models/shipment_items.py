"""Itemized shipment contents at the aliquot level."""

from sqlalchemy import Column, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class ShipmentItem(Base):
    __tablename__ = "shipment_items"

    shipment_id = Column(UUID(as_uuid=True), ForeignKey("shipments.id", ondelete="CASCADE"), index=True, nullable=False)
    aliquot_id = Column(UUID(as_uuid=True), ForeignKey("aliquots.id", ondelete="RESTRICT"), index=True, nullable=False)

    shipped_qty = Column(Float, nullable=True)
    units = Column(String(16), nullable=True)
    conditions = Column(String(128), nullable=True)  # e.g., dry ice, cold chain

