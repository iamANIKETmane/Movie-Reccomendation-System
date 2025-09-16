"""SQLAlchemy model representing sample shipments."""

from sqlalchemy import Column, Date, Enum, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, Date, Enum, ForeignKey, String
from . import Base


class Shipment(Base):
    """Track transfers of sample material between locations."""

    __tablename__ = "shipments"

    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id"), unique=True)
    from_location = Column(UUID(as_uuid=True))
    to_location = Column(UUID(as_uuid=True))
    ship_date = Column(Date)
    arrival_date = Column(Date)
    tracking_number = Column(String)
    carrier = Column(String)
    status = Column(Enum("pending", "in transit", "delivered", "lost", name="shipment_statuses"))

    project_type = Column(String)

    __mapper_args__ = {
        "polymorphic_on": project_type,
        "polymorphic_identity": "shipment",
    }
