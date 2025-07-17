from fastapi import APIRouter, Depends
from sqlalchemy import select, distinct
from app.db.session import get_db
from sqlalchemy.orm import Session
from app.import_registry import import_registry

router = APIRouter()

@router.get("/distinct/{table}/{field}")
def get_distinct_field_values(table: str, field: str, db: Session = Depends(get_db)):
    if table not in import_registry:
        return []
    model = import_registry[table]["model"]
    if not hasattr(model, field):
        return []
    stmt = select(distinct(getattr(model, field))).limit(100)
    return [row[0] for row in db.execute(stmt).all() if row[0] is not None]
