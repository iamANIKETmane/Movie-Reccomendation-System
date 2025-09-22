"""SQLAlchemy model representing sample shipments."""

from sqlalchemy import Column, Date, Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from . import Base


class Shipment(Base):
    """Track transfers of sample material between locations."""

    __tablename__ = "shipments"

    sample_uuid = Column(UUID(as_uuid=True), ForeignKey("samples.sample_uuid"), unique=True)
    from_location = Column(UUID(as_uuid=True), ForeignKey("locations.location_id"))
    to_location = Column(UUID(as_uuid=True), ForeignKey("locations.location_id"))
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
