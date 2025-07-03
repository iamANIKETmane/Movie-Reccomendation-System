from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class SampleBase(BaseModel):
    project: str
    project_id: Optional[str] = None
    study: Optional[str] = None
    study_id: Optional[str] = None
    transplant_length: Optional[str] = None
    model_org: Optional[str] = None
    organ: Optional[str] = None
    knockout: Optional[str] = None
    product: Optional[str] = None
    breed: Optional[str] = None
    tissue_type: Optional[str] = None
    provider: Optional[str] = None
    source: Optional[str] = None
    n_aliquots: Optional[int] = None
    timepoint: Optional[str] = None
    location: Optional[str] = None
    temperature: Optional[float] = None


class SampleCreate(SampleBase):
    pass


class Sample(SampleBase):
    sample_id: UUID

    class Config:
        orm_mode = True
