"""Physical containers that hold aliquots (e.g., tubes, plates)."""

from sqlalchemy import Column, Enum, String

from . import Base


class Container(Base):
    __tablename__ = "containers"

    kind = Column(String(32), nullable=False)  # tube, plate, vial, etc.
    barcode = Column(String(128), unique=True, index=True, nullable=True)
    capacity = Column(String(32), nullable=True)  # e.g., "2 mL" or numeric+units if preferred
    material = Column(String(32), nullable=True)  # plastic, glass, etc.

