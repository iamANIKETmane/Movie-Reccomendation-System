"""Administrative helper functions for managing privileged users.

Purpose:
    Provide scripts and utilities that create or modify administrator accounts.

Usage:
    from app.admin.user_tools import *

Key Sections:
    - Helper routines: orchestrate database changes for admin users.
"""
# app/admin/user_tools.py

from app.models.users import User
from sqlalchemy.orm import Session
import uuid

def create_user(
    db: Session,
    email: str,
    name: str = None,
    role: str = "user",
    is_verified: bool = True,
) -> User:
    user = db.query(User).filter_by(email=email).first()
    if user:
        return user  # Optionally raise if duplicates not allowed

    new_user = User(
        id=str(uuid.uuid4()),
        email=email,
        name=name,
        role=role,
    )

    if hasattr(User, "is_verified"):
        setattr(new_user, "is_verified", is_verified)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user






