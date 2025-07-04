class ScoreBase(BaseModel):
    sample_id: UUID
    time_to_sample: Optional[int]
    preciousness: Optional[int]
    priority_level: Optional[int]
    tissue_quality: Optional[int]
    processing_compatibility: Optional[int]
    metadata_completeness: Optional[int]
    downstream_impact: Optional[int]
    cost_to_run: Optional[int]
    previous_failures: Optional[int]
    weighted_score: Optional[float]
    recommendation: Optional[str]
    project_type: Optional[str] = None

class ScoreCreate(ScoreBase):
    pass

class Score(ScoreBase):
    id: UUID
    class Config:
        from_attributes = True
