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
from fastapi import APIRouter, Depends, HTTPException, Response, Body, Request, Query
from fastapi.responses import StreamingResponse 
from sqlalchemy.orm import Session
from app import crud, schemas
from app.schemas.samples import Sample, SampleCreate
from app.db.session import get_db
from app.crud import get_sample, get_samples, create_sample, delete_sample  #
from typing import List
import uuid
import io
import csv
import pandas as pd

# 👇 Direct schema imports from split files
router = APIRouter(prefix="/samples", tags=["samples"])

@router.get("/", response_model=List[Sample])
def list_samples(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_samples(db, skip=skip, limit=limit)

@router.delete("/{sample_id}", response_model=Sample)
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    sample = crud.delete_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample

@router.post("/", response_model=Sample)
def create_sample(sample:SampleCreate, db: Session = Depends(get_db)):
    return crud.create_sample(db, sample)

@router.get("/export", response_class=Response)
@router.get("/export", response_class=Response)
def export_samples(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
    format: str = Query("csv"),
    db: Session = Depends(get_db)
):
    query = db.query(Sample)
    fields = list(Sample.model_fields.keys())  # keep this loop

    # Apply dynamic filters based on query parameters
    for field in Sample.model_fields:
        if field in {"skip", "limit", "format"}:
            continue  # avoid filtering on control params
        value = request.query_params.get(field)
        if value:
            col = getattr(Sample, field, None)
            if col is not None:
                query = query.filter(col == value)

    samples = query.offset(skip).limit(limit).all()
    if not samples:
        raise HTTPException(status_code=404, detail="No samples found")

    if format == "xlsx":
        import pandas as pd
        output = io.BytesIO()
        df = pd.DataFrame([{field: getattr(s, field, None) for field in fields} for s in samples])
        df.to_excel(output, index=False)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=samples_export.xlsx"}
        )

    # Default: CSV
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(fields)
    for s in samples:
        writer.writerow([getattr(s, field, "") for field in fields])
    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=samples_export.csv"
    return response

@router.get("/{sample_id}", response_model=Sample)
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    db_sample = crud.get_sample(db, sample_id)
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return db_sample

@router.post("/import", tags=["samples"])
def import_samples_bulk(
    samples: List[SampleCreate] = Body(...),
    db: Session = Depends(get_db)
):
    results = []
    for sample in samples:
        try:
            created = crud.create_sample(db, sample)
            results.append({"sample_id": str(created.sample_id), "status": "imported"})
        #TODO Automate the listing of sample fields in the export
        except Exception as e:
            results.append({
                "sample_id": str(sample.sample_id) if hasattr(sample, "sample_id") else "unknown",
                "status": "failed",
                "error": str(e)
            })
    return {"results": results}
