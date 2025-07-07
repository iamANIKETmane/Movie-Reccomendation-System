from .base_model import BaseModel
from sqlalchemy.orm import declarative_base

Base = declarative_base(cls=BaseModel)

# Explicitly import all models so Alembic can detect them
from .users import User                #no dependencies
from .locations import Location        #no dependencies
from .projects import Project          #depends on users
from .samples import Sample            #depends on projects, locations
from .shipments import Shipment        #depends on samples
from .scores import Score              #depends on samples
from .documents import Document              #depends on samples
from .requests import Request             #depends on samples
