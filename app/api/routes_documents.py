from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.documents import LinkedDocument
from app.schemas.documents import LinkedDocumentCreate

router = APIRouter()

@router.post("/linked-documents")
def create_linked_document(doc: LinkedDocumentCreate, db: Session = Depends(get_db)):
    try:
        new_doc = LinkedDocument(**doc.dict())
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
        return {"status": "success", "id": new_doc.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
