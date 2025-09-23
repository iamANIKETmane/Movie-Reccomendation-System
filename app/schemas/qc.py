"""Pydantic schemas for QC runs and results."""

from typing import Optional, Any, Dict
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel


class QcRunBase(BaseModel):
    protocol: Optional[str] = None
    instrument: Optional[str] = None
    run_at: Optional[datetime] = None
    run_metadata: Optional[Dict[str, Any]] = None


class QcRunCreate(QcRunBase):
    pass


class QcRun(QcRunBase):
    id: UUID

    class Config:
        from_attributes = True


class QcResultBase(BaseModel):
    qc_run_id: UUID
    sample_id: Optional[UUID] = None
    aliquot_id: Optional[UUID] = None
    metric: str
    value: Optional[float] = None
    units: Optional[str] = None
    passed: Optional[bool] = None
    notes: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None


class QcResultCreate(QcResultBase):
    pass


class QcResult(QcResultBase):
    id: UUID

    class Config:
        from_attributes = True
