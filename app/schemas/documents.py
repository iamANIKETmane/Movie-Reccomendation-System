from pydantic import BaseModel

class LinkedDocumentCreate(BaseModel):
    project: str
    link: str
