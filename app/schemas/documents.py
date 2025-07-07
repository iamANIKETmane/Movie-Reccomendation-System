from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentBase(BaseModel):
    project: str
    link: str

class DocumentCreate(DocumentBase):
    pass

class DocumentRead(DocumentBase):
    id: str
    created_at: Optional[datetime]

    model_config = {
        "from_attributes": True
    }
