from sqlalchemy.orm import declarative_base
from .base_model import BaseModel

Base = declarative_base(cls=BaseModel)