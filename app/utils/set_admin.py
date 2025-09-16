"""Utility for provisioning an admin user in the local database.

Purpose:
    Seed a known administrator account so the application can be accessed
    immediately after a fresh database reset.

Usage:
    python app/utils/set_admin.py
    set_admin("user@example.com", "Admin Name")

Key Sections:
    - set_admin: opens a session, delegates to create_user, and prints the result.
"""

from sqlalchemy.orm import Session

from app.admin.user_tools import create_user
from app.db.session import SessionLocal


def set_admin(email: str, name: str | None = None) -> None:
    """Create or update an administrator account with the supplied identity."""
    db: Session = SessionLocal()
    try:
        user = create_user(db, email=email, name=name, role="Admin")
        print(f"Admin user ready: {user.email}")
    finally:
        db.close()


if __name__ == "__main__":
    set_admin("justin.little@nyulangone.org", "Justin Little")
