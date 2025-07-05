# app/schemas/users.py

from pydantic import BaseModel, EmailStr
from uuid import UUID

class UserBase(BaseModel):
    user_id: UUID
    name: str
    email: EmailStr
    role: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: UUID
    class Config:
        from_attributes = True
