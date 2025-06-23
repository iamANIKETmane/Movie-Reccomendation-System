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
