# -----------------------------
# app/api/routes_samples.py
# -----------------------------
# SAMPLE EXPORT USAGE:
# To download sample data as CSV, use:
#   GET /samples/export
# Optional query parameters:
#   - project_id=<uuid>
#   - status=stored
#   - sample_type=tissue
#   - benchling_id=ABC123
#
# Optional format:
#   - format=csv (default)
#   - format=xlsx
#
# Example:
#   /samples/export?project_id=123e4567-e89b-12d3-a456-426614174000&status=stored
# -----------------------------
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app import crud, schemas
from app.dependencies import get_db
from typing import List
import uuid

# 👇 Direct schema imports from split files
from app.schemas.samples import Sample, SampleCreate
from app.crud import get_sample, get_samples, create_sample, delete_sample  # 

router = APIRouter(prefix="/samples", tags=["samples"])

@router.get("/", response_model=List[schemas.Sample])
def list_samples(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_samples(db, skip=skip, limit=limit)

@router.get("/{sample_id}", response_model=schemas.Sample)
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    db_sample = crud.get_sample(db, sample_id)
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return db_sample

@router.delete("/{sample_id}", response_model=schemas.Sample)
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    sample = crud.delete_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample

@router.post("/", response_model=schemas.Sample)
def create_sample(sample: schemas.SampleCreate, db: Session = Depends(get_db)):
    return crud.create_sample(db, sample)

@router.get("/export", response_class=Response)
# Add ?format=xlsx to export as Excel
def export_samples(
    skip: int = 0,
    limit: int = 100,
    project_id: uuid.UUID = None,
    status: str = None,
    sample_type: str = None,
    benchling_id: str = None,
    format: str = "csv",
    db: Session = Depends(get_db)
):
    query = db.query(Sample)
    if project_id:
        query = query.filter(Sample.project_id == project_id)
    if status:
        query = query.filter(Sample.status == status)
    if sample_type:
        query = query.filter(Sample.sample_type == sample_type)
    if benchling_id:
        query = query.filter(Sample.benchling_id == benchling_id)

    samples = query.offset(skip).limit(limit).all()
    if not samples:
        raise HTTPException(status_code=404, detail="No samples found")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["sample_id", "sample_name", "status", "sample_type", "benchling_id", "received_date"])
    for s in samples:
        writer.writerow([
            s.sample_id, s.sample_name, s.status, s.sample_type,
            s.benchling_id, s.received_date
        ])

    if format == "xlsx":
        import pandas as pd
        from fastapi.responses import StreamingResponse

        df = pd.DataFrame([
            {
                "sample_id": s.sample_id,
                "sample_name": s.sample_name,
                "status": s.status,
                "sample_type": s.sample_type,
                "benchling_id": s.benchling_id,
                "received_date": s.received_date
            } for s in samples
        ])
        stream = io.BytesIO()
        df.to_excel(stream, index=False)
        stream.seek(0)
        return StreamingResponse(
            stream,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=samples_export.xlsx"}
        )
    else:
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=samples_export.csv"
        return response
    return response