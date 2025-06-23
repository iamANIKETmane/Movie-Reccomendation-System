"""
project structure for a FastAPI application with SQLAlchemy, Celery, and Alembic.
This structure includes models, schemas, CRUD operations, API routes, and background tasks.

project/
├── alembic/
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── auth.py
│   ├── dependencies.py
│   ├── background.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes_samples.py
│   │   ├── routes_projects.py
│   │   └── routes_auth.py
├── celery_worker.py
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env"""

# -----------------------------
# app/models.py
# -----------------------------
from sqlalchemy import Column, String, Integer, Date, Float, Text, ForeignKey, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    role = Column(Enum('Admin', 'Researcher', 'Viewer', name='user_roles'))

class Project(Base):
    __tablename__ = 'projects'
    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_name = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(UUID(as_uuid=True), ForeignKey('users.user_id'))
    created_at = Column(TIMESTAMP)

class Location(Base):
    __tablename__ = 'locations'
    location_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    type = Column(Enum('Storage', 'Transit', name='location_types'))
    address = Column(Text)
    contact_info = Column(Text)

class Sample(Base):
    __tablename__ = 'samples'
    sample_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_name = Column(String, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.project_id'))
    status = Column(Enum('in transit', 'stored', 'used', 'archived', name='sample_statuses'))
    sample_type = Column(String)
    benchling_id = Column(String)
    received_date = Column(Date)
    current_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    notes = Column(Text)
    created_at = Column(TIMESTAMP)

class Shipment(Base):
    __tablename__ = 'shipments'
    shipment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.sample_id'))
    from_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    to_location = Column(UUID(as_uuid=True), ForeignKey('locations.location_id'))
    ship_date = Column(Date)
    arrival_date = Column(Date)
    tracking_number = Column(String)
    carrier = Column(String)
    status = Column(Enum('pending', 'in transit', 'delivered', 'lost', name='shipment_statuses'))

class Score(Base):
    __tablename__ = 'scores'
    sample_id = Column(UUID(as_uuid=True), ForeignKey('samples.sample_id'), primary_key=True)
    time_to_sample = Column(Integer)
    sample_quantity = Column(Integer)
    preciousness = Column(Integer)
    priority_level = Column(Integer)
    tissue_quality = Column(Integer)
    processing_compatibility = Column(Integer)
    metadata_completeness = Column(Integer)
    downstream_impact = Column(Integer)
    cost_to_run = Column(Integer)
    previous_failures = Column(Integer)
    weighted_score = Column(Float)
    recommendation = Column(Enum('Yes', 'No', 'Review', name='recommendation_statuses'))



# -----------------------------
# app/crud.py
# -----------------------------
from sqlalchemy.orm import Session
from . import models, schemas
import uuid

def create_sample(db: Session, sample: schemas.SampleCreate) -> models.Sample:
    db_sample = models.Sample(**sample.dict())
    db.add(db_sample)
    db.commit()
    db.refresh(db_sample)
    return db_sample

def get_sample(db: Session, sample_id: uuid.UUID) -> models.Sample:
    return db.query(models.Sample).filter(models.Sample.sample_id == sample_id).first()

def get_samples(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Sample).offset(skip).limit(limit).all()

def delete_sample(db: Session, sample_id: uuid.UUID):
    sample = db.query(models.Sample).filter(models.Sample.sample_id == sample_id).first()
    if sample:
        db.delete(sample)
        db.commit()
    return sample

# -----------------------------
# app/api/routes_samples.py
# -----------------------------
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..dependencies import get_db
import uuid

router = APIRouter(prefix="/samples", tags=["samples"])

@router.post("/", response_model=schemas.Sample)
def create_sample(sample: schemas.SampleCreate, db: Session = Depends(get_db)):
    return crud.create_sample(db, sample)

@router.get("/{sample_id}", response_model=schemas.Sample)
def read_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    db_sample = crud.get_sample(db, sample_id)
    if db_sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return db_sample

@router.get("/", response_model=list[schemas.Sample])
def list_samples(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_samples(db, skip=skip, limit=limit)

@router.delete("/{sample_id}", response_model=schemas.Sample)
def delete_sample(sample_id: uuid.UUID, db: Session = Depends(get_db)):
    sample = crud.delete_sample(db, sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample
