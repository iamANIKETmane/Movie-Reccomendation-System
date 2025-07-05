# scripts/set_admin.py

from app.db.session import SessionLocal
from app.admin.user_tools import create_user
from sqlalchemy.orm import Session

def set_admin(email: str, name: str = None):
    db: Session = SessionLocal()
    try:
        user = create_user(db, email=email, name=name, role="Admin")
        print(f"✅ Admin user ready: {user.email}")
    finally:
        db.close()

if __name__ == "__main__":
    set_admin("justin.little@nyulangone.org", "Justin Little")
