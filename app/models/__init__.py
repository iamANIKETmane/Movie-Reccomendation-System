"""SQLAlchemy base declarative setup and model imports."""

from sqlalchemy.orm import declarative_base

from .base_model import BaseModel

Base = declarative_base(cls=BaseModel)

# Explicitly import models so Alembic autogeneration can discover them.
from .documents import Document
from .locations import Location
from .projects import Project
from .requests import Request
from .samples import Sample
from .scores import Score
from .shipments import Shipment
from .users import User
