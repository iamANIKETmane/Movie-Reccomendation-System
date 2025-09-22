"""FastAPI routes serving Samples operations.

Purpose:
    Provide list, detail, export, and delete endpoints for sample records.

Usage:
    from app.api.routers import routes_samples
    app.include_router(routes_samples.router)

Key Sections:
    - router: configured with the `/samples` prefix.
    - list_samples/export_samples: core data access patterns for the UI.
"""
# app/api/routes_samples.py

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query
from fastapi.responses import StreamingResponse  # type: ignore
from sqlalchemy.orm import Session
from sqlalchemy import select, distinct
import pandas as pd  # type: ignore
import io
import uuid
from app.import_registry import import_registry
from app.schemas.samples import Sample, SampleOut
from app.db.session import get_db

# Initialise router for sample-related endpoints.  Prefixing paths
# with "/samples" groups these under the same tag in the OpenAPI doc.
router = APIRouter(prefix="/samples", tags=["samples"])

# Extract the list of sample fields from the Pydantic schema.  This is
# later used when serialising ORM objects into a DataFrame for export.
fields = [
    field for field in Sample.model_fields.keys() if field not in {"sample_uuid"}
]

@router.get("/", response_model=list[SampleOut])
def list_samples(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1),
    db: Session = Depends(get_db),
):
    """
    List samples with optional pagination.

    Returns a list of Sample schemas.  Pagination is controlled by
    the `skip` and `limit` query parameters.  The default limit is
    100 records.
    """
    model = import_registry["samples"]["model"]
    schema = import_registry["samples"]["schema"]

    query = db.query(model).offset(skip).limit(limit)
    objs = query.all()
    return [SampleOut.model_validate(obj) for obj in objs]

# GET
@router.get("/{sample_id}", response_model=SampleOut)
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    model = import_registry["samples"]["model"]
    schema = import_registry["samples"]["schema"]

    db_sample = db.query(model).filter(model.id == sample_id).first()
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")

    return SampleOut.model_validate(db_sample)

@router.get("/distinct/{table}/{field}")
def get_distinct_field_values(table: str, field: str, db=Depends(get_db)):
    model = import_registry[table]["model"]
    if not hasattr(model, field):
        return []
    stmt = select(distinct(getattr(model, field))).limit(100)
    return [row[0] for row in db.execute(stmt).all() if row[0] is not None]

@router.get("/export")
def export_samples(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1),
    format: str = Query("csv", pattern="^(csv|xlsx)$"),
    db: Session = Depends(get_db),
):
    """
    Export samples to CSV or XLSX.

    This endpoint returns a subset of sample records in either CSV or XLSX
    format.  Clients can optionally provide query parameters that match
    sample fields to filter the exported dataset.  For example, a
    request to `/samples/export?project_id=<uuid>` will only include
    samples belonging to that project.  Pagination is supported via
    `skip` and `limit`.

    Query parameters:
      - skip: number of records to skip from the start (pagination)
      - limit: maximum number of records to return
      - format: `csv` or `xlsx` (default: csv)
      - <sample_field>: value to filter by (e.g. project_id=...)

    Returns a streaming response with the appropriate content type and
    Content-Disposition header so that browsers will prompt for
    download.
    """
    # Look up the SQLAlchemy model for samples from the dynamic registry
    model = import_registry["samples"]["model"]
    # Build a base query on the samples table
    query = db.query(model)

    # Apply dynamic filters based on query params.  We iterate over
    # fields defined on the schema to avoid accidentally filtering on
    # unsupported fields.
    for field in fields:
        if field in {"skip", "limit", "format"}:
            continue
        value = request.query_params.get(field)
        if value is not None and value != "":
            col = getattr(model, field, None)
            if col is not None:
                query = query.filter(col == value)

    # Apply offset/limit for pagination
    samples = query.offset(skip).limit(limit).all()
    if not samples:
        raise HTTPException(status_code=404, detail="No samples found")

    # Serialise each sample row into a dict keyed by field names.  We use
    # getattr to gracefully handle any missing attributes.
    rows = [
        {field: getattr(s, field, None) for field in fields}
        for s in samples
    ]

    # Construct a DataFrame for easy CSV/XLSX generation
    df = pd.DataFrame(rows, columns=fields)

    # Output as XLSX if requested
    if format == "xlsx":
        buffer = io.BytesIO()
        df.to_excel(buffer, index=False)
        buffer.seek(0)
        return StreamingResponse(
            buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=samples_export.xlsx"},
        )

    # Default to CSV
    csv_str_io = io.StringIO()
    df.to_csv(csv_str_io, index=False)
    return Response(
        content=csv_str_io.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=samples_export.csv"},
    )

#DELETE
@router.delete("/{sample_id}", response_model=SampleOut)
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    model = import_registry["samples"]["model"]
    schema = import_registry["samples"]["schema"]

    obj = db.query(model).filter(model.id == sample_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Sample not found")

    db.delete(obj)
    db.commit()

    return SampleOut.model_validate(obj)







