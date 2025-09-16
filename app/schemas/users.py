"""Pydantic schema models for User payloads.

Purpose:
    Validate request and response bodies associated with User resources.

Usage:
    from app.schemas.users import User

Key Sections:
    - User: data structure and field validation rules.
"""
# app/schemas/users.py

from pydantic import BaseModel
from uuid import UUID

class UserBase(BaseModel):
    user_id: UUID
    name: str
    # EmailStr requires the optional `email_validator` dependency.  To
    # avoid runtime import errors when that library is not installed,
    # simply treat email addresses as plain strings.  Basic email
    # validation can be reintroduced later if desired by installing
    # email-validator and switching this annotation back.
    email: str
    role: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: UUID
    class Config:
        from_attributes = True






