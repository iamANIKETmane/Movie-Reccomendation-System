from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class LinkedDocumentBase(BaseModel):
    project: str
    link: str


class LinkedDocumentCreate(LinkedDocumentBase):
    pass


class LinkedDocumentRead(LinkedDocumentBase):
    id: str
    created_at: Optional[datetime]

    model_config = {
        "from_attributes": True
    }
