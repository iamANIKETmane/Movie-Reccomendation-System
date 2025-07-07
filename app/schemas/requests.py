from pydantic import BaseModel
from datetime import date, datetime
from enum import Enum
from typing import Optional

class RequestStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

class RequestBase(BaseModel):
    project: str
    sample_id: str
    start_date: date
    end_date: date
    status: RequestStatus = RequestStatus.pending  # ✅ typed and defaulted

class RequestCreate(RequestBase):
    pass

class RequestRead(RequestBase):
    id: str
    created_at: Optional[datetime]

    model_config = {
        "from_attributes": True
    }
