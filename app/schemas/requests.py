from pydantic import BaseModel
from datetime import date

class SampleRequestCreate(BaseModel):
    project: str
    sample_id: str
    start_date: date
    end_date: date
    status: str
