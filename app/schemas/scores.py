"""Pydantic schema models for Score payloads.

Purpose:
    Validate request and response bodies associated with Score resources.

Usage:
    from app.schemas.scores import Score

Key Sections:
    - Score: data structure and field validation rules.
"""
from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ScoreBase(BaseModel):
    sample_uuid: UUID
    time_to_sample: Optional[int]
    preciousness: Optional[int]
    priority_level: Optional[int]
    tissue_quality: Optional[int]
    processing_compatibility: Optional[int]
    metadata_completeness: Optional[int]
    downstream_impact: Optional[int]
    cost_to_run: Optional[int]
    previous_failures: Optional[int]
    recommendation: Optional[str]
    weighted_score: Optional[float]

    project_type: Optional[str] = None

class ScoreCreate(ScoreBase):
    pass

class Score(ScoreBase):
    id: UUID
    class Config:
        from_attributes = True





