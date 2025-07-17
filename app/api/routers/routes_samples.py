# app/api/routes_samples.py

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, distinct
from app import import_registry
from app.schemas.samples import Sample
from app.db.session import get_db
import uuid

router = APIRouter(prefix="/samples", tags=["samples"])

fields = list(Sample.model_fields.keys())

#GET 
@router.get("/{sample_id}")
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    model = import_registry["samples"]["model"]
    schema = import_registry["samples"]["schema"]

    db_sample = db.query(model).filter(model.id == sample_id).first()
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")

    return schema.model_validate(db_sample)

@router.get("/distinct/{table}/{field}")
def get_distinct_field_values(table: str, field: str, db=Depends(get_db)):
    model = import_registry[table]["model"]
    if not hasattr(model, field):
        return []
    stmt = select(distinct(getattr(model, field))).limit(100)
    return [row[0] for row in db.execute(stmt).all() if row[0] is not None]

#TODO may not be necessary
'''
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
'''

#DELETE
@router.delete("/{sample_id}")
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    model = import_registry["samples"]["model"]
    schema = import_registry["samples"]["schema"]

    obj = db.query(model).filter(model.id == sample_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Sample not found")

    db.delete(obj)
    db.commit()

    return schema.model_validate(obj)




