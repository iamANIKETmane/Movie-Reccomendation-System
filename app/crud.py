"""Centralized CRUD helpers for the SampleDatabase domain models.

Purpose:
    Keep database access patterns consistent by routing all create/read/
    update/delete operations for each SQLAlchemy model through this module.

Usage:
    from app import crud
    sample = crud.create_sample(db, sample_payload)

Key Sections:
    - Sample operations: create_sample, get_sample, list_samples, etc.
    - Project/Document/Location helpers: manage auxiliary reference data.
    - Request/Shipment/Score utilities: support downstream workflows.
"""
# -----------------------------
# app/crud.py
# -----------------------------
from sqlalchemy.orm import Session
from . import models
from . import schemas
import uuid

#SAMPLES CRUD OPERATIONS
def create_sample(db: Session, sample: schemas.samples.SampleCreate) -> models.samples.Sample:
    db_sample = models.samples.Sample(**sample.model_dump())
    db.add(db_sample)
    db.commit()
    db.refresh(db_sample)
    return db_sample

def get_sample(db: Session, sample_id: uuid.UUID) -> models.samples.Sample:
    """
    Fetch a single sample by its UUID.  This function previously referenced
    `models.sample.Sample`, which does not exist (the module is pluralized
    under `models.samples`).  Using the correct model ensures the query
    executes without raising an `AttributeError`.
    """
    return (
        db.query(models.samples.Sample)
        .filter(models.samples.Sample.sample_id == sample_id)
        .first()
    )

def get_samples(db: Session, skip: int = 0, limit: int = 100):
    """Return a paginated list of samples."""
    return (
        db.query(models.samples.Sample)
        .offset(skip)
        .limit(limit)
        .all()
    )

def delete_sample(db: Session, sample_id: uuid.UUID):
    """
    Delete a sample by its UUID.  Correctly references the pluralised `samples`
    module when filtering on the sample_id.  If found, the sample is removed
    from the database and returned; otherwise returns None.
    """
    sample = (
        db.query(models.samples.Sample)
        .filter(models.samples.Sample.sample_id == sample_id)
        .first()
    )
    if sample:
        db.delete(sample)
        db.commit()
    return sample

#LOCATIONS CRUD OPERATIONS
def create_location(db: Session, location: schemas.locations.LocationCreate) -> models.locations.Location:
    db_location = models.locations.Location(**location.dict())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location

def get_location(db: Session, location_id: uuid.UUID) -> models.locations.Location:
    """
    Retrieve a single location by UUID.  The previous implementation mixed
    namespaced attributes (using `models.Location` instead of
    `models.locations.Location` in the filter), which would raise an
    AttributeError.  This function consistently references the pluralised
    module.
    """
    return (
        db.query(models.locations.Location)
        .filter(models.locations.Location.location_id == location_id)
        .first()
    )


def get_locations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.locations.Location).offset(skip).limit(limit).all()

def delete_location(db: Session, location_id: uuid.UUID):
    location = db.query(models.locations.Location).filter(models.locations.Location.location_id == location_id).first()
    if location:
        db.delete(location)
        db.commit()
    return location

# Project CRUD
def create_project(db: Session, project:schemas.projects.ProjectCreate) -> models.projects.Project:
    db_project = models.projects.Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


def get_project(db: Session, project_id: uuid.UUID) -> models.projects.Project:
    return db.query(models.projects.Project).filter(models.projects.Project.project_id == project_id).first()


def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.projects.Project).offset(skip).limit(limit).all()


def delete_project(db: Session, project_id: uuid.UUID):
    project = db.query(models.projects.Project).filter(models.projects.Project.project_id == project_id).first()
    if project:
        db.delete(project)
        db.commit()
    return project

# Shipment CRUD
def create_shipment(db: Session, shipment:schemas.shipments.ShipmentCreate) -> models.shipments.Shipment:
    db_shipment = models.shipments.Shipment(**shipment.dict())
    db.add(db_shipment)
    db.commit()
    db.refresh(db_shipment)
    return db_shipment

def get_shipment(db: Session, shipment_id: uuid.UUID) -> models.shipments.Shipment:
    return db.query(models.shipments.Shipment).filter(models.shipments.Shipment.id == shipment_id).first()


def get_shipments(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.shipments.Shipment).offset(skip).limit(limit).all()


def delete_shipment(db: Session, shipment_id: uuid.UUID):
    shipment = db.query(models.shipments.Shipment).filter(models.shipments.Shipment.id == shipment_id).first()
    if shipment:
        db.delete(shipment)
        db.commit()
    return shipment

# User CRUD
def create_user(db: Session, user:schemas.users.UserCreate) -> models.users.User:
    db_user = models.users.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db: Session, user_id: uuid.UUID) -> models.users.User:
    return db.query(models.users.User).filter(models.users.User.id == user_id).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.users.User).offset(skip).limit(limit).all()


def delete_user(db: Session, user_id: uuid.UUID):
    user = db.query(models.users.User).filter(models.users.User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user

# Score CRUD
def create_score(db: Session, score:schemas.scores.ScoreCreate) -> models.scores.Score:
    db_score = models.scores.Score(**score.dict())
    db.add(db_score)
    db.commit()
    db.refresh(db_score)
    return db_score


def get_score(db: Session, score_id: uuid.UUID) -> models.scores.Score:
    return db.query(models.scores.Score).filter(models.scores.Score.id == score_id).first()

def get_scores(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.scores.Score).offset(skip).limit(limit).all()

def read_score(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.scores.Score).offset(skip).limit(limit).all()

def list_scores(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.scores.Score).offset(skip).limit(limit).all()

def delete_score(db: Session, score_id: uuid.UUID):
    score = db.query(models.scores.Score).filter(models.scores.Score.id == score_id).first()
    if score:
        db.delete(score)
        db.commit()
    return score

#DOCUMENTS CRUD OPERATIONS
def create_document(db: Session, document: schemas.documents.DocumentCreate) -> models.documents.Document:
    db_document = models.documents.Document(**document.dict())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

def get_document(db: Session, document_id: str) -> models.documents.Document:
    return db.query(models.documents.Document).filter(models.documents.Document.id == document_id).first()

def get_documents(db: Session, skip: int = 0, limit: int = 100) -> list[models.documents.Document]:
    return db.query(models.documents.Document).offset(skip).limit(limit).all()

def delete_document(db: Session, document_id: str) -> models.documents.Document | None:
    document = db.query(models.documents.Document).filter(models.documents.Document.id == document_id).first()
    if document:
        db.delete(document)
        db.commit()
    return document

#REQUESTS CRUD OPERATIONS
def create_request(db: Session, request: schemas.requests.RequestCreate) -> models.requests.Request:
    db_request = models.requests.Request(**request.dict())
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

def get_request(db: Session, request_id: str) -> models.requests.Request | None:
    return db.query(models.requests.Request).filter(models.requests.Request.id == request_id).first()

def get_requests(db: Session, skip: int = 0, limit: int = 100) -> list[models.requests.Request]:
    return db.query(models.requests.Request).offset(skip).limit(limit).all()

def delete_request(db: Session, request_id: str) -> models.requests.Request | None:
    request = db.query(models.requests.Request).filter(models.requests.Request.id == request_id).first()
    if request:
        db.delete(request)
        db.commit()
    return request




