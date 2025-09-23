"""Pydantic schemas for Experiments linked to Samples."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ExperimentBase(BaseModel):
    sample_id: UUID
    name: Optional[str] = None
    benchling_id: Optional[str] = None
    description: Optional[str] = None
    run_at: Optional[datetime] = None


class ExperimentCreate(ExperimentBase):
    pass


class Experiment(ExperimentBase):
    id: UUID

    class Config:
        from_attributes = True

