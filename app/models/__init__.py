from .base_model import Base
from sqlalchemy.orm import declarative_base

#Base = declarative_base(cls=BaseModel)

# Explicitly import all models so Alembic can detect them
from .users import User
from .projects import Project
from .locations import Location
from .shipments import Shipment
from .scores import Score
from .samples import Sample