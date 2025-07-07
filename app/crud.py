# -----------------------------
# app/crud.py
# -----------------------------
from sqlalchemy.orm import Session
from . import models
from app.schemas.samples import SampleCreate
from app.schemas.locations import LocationCreate
from app.schemas.projects import ProjectCreate
from app.schemas.shipments import ShipmentCreate
from app.schemas.users import UserCreate
from app.schemas.scores import ScoreCreate
from app.schemas.documents import LinkedDocumentCreate
from app.models.documents import LinkedDocument
from app.models.requests import SampleRequest
from app.schemas.requests import SampleRequestCreate

import uuid

#SAMPLES CRUD OPERATIONS
def create_sample(db: Session, sample: SampleCreate) -> models.Sample:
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

#LOCATIONS CRUD OPERATIONS
def create_location(db: Session, location: LocationCreate) -> models.Location:
    db_location = models.Location(**location.dict())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location


def get_location(db: Session, location_id: uuid.UUID) -> models.Location:
    return db.query(models.Location).filter(models.Location.location_id == location_id).first()


def get_locations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Location).offset(skip).limit(limit).all()


def delete_location(db: Session, location_id: uuid.UUID):
    location = db.query(models.Location).filter(models.Location.location_id == location_id).first()
    if location:
        db.delete(location)
        db.commit()
    return location

# Project CRUD
def create_project(db: Session, project:ProjectCreate) -> models.Project:
    db_project = models.Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


def get_project(db: Session, project_id: uuid.UUID) -> models.Project:
    return db.query(models.Project).filter(models.Project.project_id == project_id).first()


def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Project).offset(skip).limit(limit).all()


def delete_project(db: Session, project_id: uuid.UUID):
    project = db.query(models.Project).filter(models.Project.project_id == project_id).first()
    if project:
        db.delete(project)
        db.commit()
    return project

# Shipment CRUD
def create_shipment(db: Session, shipment:ShipmentCreate) -> models.Shipment:
    db_shipment = models.Shipment(**shipment.dict())
    db.add(db_shipment)
    db.commit()
    db.refresh(db_shipment)
    return db_shipment

def get_shipment(db: Session, shipment_id: uuid.UUID) -> models.Shipment:
    return db.query(models.Shipment).filter(models.Shipment.id == shipment_id).first()


def get_shipments(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Shipment).offset(skip).limit(limit).all()


def delete_shipment(db: Session, shipment_id: uuid.UUID):
    shipment = db.query(models.Shipment).filter(models.Shipment.id == shipment_id).first()
    if shipment:
        db.delete(shipment)
        db.commit()
    return shipment

# User CRUD
def create_user(db: Session, user:UserCreate) -> models.User:
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db: Session, user_id: uuid.UUID) -> models.User:
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def delete_user(db: Session, user_id: uuid.UUID):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user

# Score CRUD
def create_score(db: Session, score:ScoreCreate) -> models.Score:
    db_score = models.Score(**score.dict())
    db.add(db_score)
    db.commit()
    db.refresh(db_score)
    return db_score


def get_score(db: Session, score_id: uuid.UUID) -> models.Score:
    return db.query(models.Score).filter(models.Score.id == score_id).first()


def get_scores(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Score).offset(skip).limit(limit).all()

def read_score(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Score).offset(skip).limit(limit).all()

def list_scores(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Score).offset(skip).limit(limit).all()

def delete_score(db: Session, score_id: uuid.UUID):
    score = db.query(models.Score).filter(models.Score.id == score_id).first()
    if score:
        db.delete(score)
        db.commit()
    return score

#DOCUMENTS CRUD OPERATIONS
def create_document(db: Session, document: LinkedDocumentCreate) -> LinkedDocument:
    db_document = LinkedDocument(**document.dict())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document


#REQUESTS CRUD OPERATIONS
def create_request(db: Session, request: SampleRequestCreate) -> SampleRequest:
    db_request = Request(**request.dict())
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request


