from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.requests import SampleRequest
from app.schemas.requests import SampleRequestCreate

router = APIRouter()

@router.post("/sample-requests")
def create_sample_request(req: SampleRequestCreate, db: Session = Depends(get_db)):
    try:
        new_req = SampleRequest(**req.dict())
        db.add(new_req)
        db.commit()
        db.refresh(new_req)
        return {"status": "success", "id": new_req.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
