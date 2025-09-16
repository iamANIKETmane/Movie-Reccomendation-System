"""FastAPI routes serving Import operations.

Purpose:
    Group HTTP endpoints for managing Import data under a shared prefix.

Usage:
    from app.api.routers import routes_import
    app.include_router(routes_import.router)

Key Sections:
    - router: APIRouter configured with resource-specific paths.
    - Endpoint handlers: CRUD-style functions backed by import_registry CRUD helpers.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Type
from pydantic import BaseModel, ValidationError
from app.db.session import get_db
from app.import_registry import import_registry  #  Import your dynamic registry
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()

@router.post("/api/import/{table_name}")
def import_table(table_name: str, data: List[dict], db: Session = Depends(get_db)):
    """
    Dynamically import validated records into any table registered in import_registry.
    """
    if table_name not in import_registry:
        raise HTTPException(status_code=400, detail=f"Table '{table_name}' not supported for import")

    schema: Type[BaseModel] = import_registry[table_name]["schema"]
    create_fn = import_registry[table_name]["create_fn"]

    results = []
    for entry in data:
        try:
            obj = schema(**entry)  # Pydantic validation
            created = create_fn(db, obj)
            results.append({
                "id": getattr(created, "id", None),
                "status": "imported"
            })
        except ValidationError as e:
            results.append({
                "id": entry.get("id", None),
                "status": "failed",
                "error": e.errors()
            })
        except Exception as e:
            results.append({
                "id": entry.get("id", None),
                "status": "failed",
                "error": str(e)
            })

    #commit changes
    try:
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")    
    
    return {"results": results}








