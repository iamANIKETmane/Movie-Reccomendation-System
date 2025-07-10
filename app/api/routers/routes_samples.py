# app/api/routes_samples.py

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app import crud
from app.schemas.samples import Sample
from app.db.session import get_db
from typing import List
import uuid
import io
import csv
import pandas as pd

router = APIRouter(prefix="/samples", tags=["samples"])

fields = list(Sample.model_fields.keys())


@router.get("/", response_model=List[Sample])
def list_samples(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_samples(db, skip=skip, limit=limit)


@router.get("/{sample_id}", response_model=Sample)
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    db_sample = crud.get_sample(db, sample_id)
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return db_sample


@router.delete("/{sample_id}", response_model=Sample)
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    sample = crud.delete_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.get("/export", response_class=Response)
def export_samples(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
    format: str = Query("csv"),
    db: Session = Depends(get_db)
):
    query = db.query(Sample)

    # Apply query param filters dynamically
    for field in Sample.model_fields:
        if field in {"skip", "limit", "format"}:
            continue
        value = request.query_params.get(field)
        if value:
            col = getattr(Sample, field, None)
            if col is not None:
                query = query.filter(col == value)

    samples = query.offset(skip).limit(limit).all()
    if not samples:
        raise HTTPException(status_code=404, detail="No samples found")

    # Convert samples to DataFrame
    df = pd.DataFrame([{field: getattr(s, field, None) for field in fields} for s in samples])

    if format == "xlsx":
        output = io.BytesIO()
        df.to_excel(output, index=False)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=samples_export.xlsx"}
        )

    # Default to CSV
    output = io.StringIO()
    df.to_csv(output, index=False)
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=samples_export.csv"}
    )
