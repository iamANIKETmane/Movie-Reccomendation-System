# -----------------------------
# app/samples.py
# -----------------------------
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
import uuid
from datetime import date

class SampleBase(BaseModel):
    sample_name: str
    project_id: uuid.UUID
    project_name: str
    status: str
    sample_type: Optional[str] = None
    benchling_id: Optional[str] = None
    received_date: Optional[date] = None
    current_location: Optional[uuid.UUID] = None
    notes: Optional[str] = None

class SampleCreate(SampleBase):
    pass

class Sample(SampleBase):
    id: uuid.UUID
    sample_id: uuid.UUID
    class Config:
        orm_mode = True