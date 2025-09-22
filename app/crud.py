"""Centralized CRUD helpers for the SampleDatabase domain models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence
from uuid import UUID

from sqlalchemy.orm import Session

from . import models, schemas


@dataclass(frozen=True)
class Repository:
    """Generic CRUD helper that encapsulates common SQLAlchemy patterns."""

    model: type
    pk_attr: str = "id"

    def _payload_to_dict(self, payload: Any) -> dict[str, Any]:
        if hasattr(payload, "model_dump"):
            return payload.model_dump()
        if hasattr(payload, "dict"):
            return payload.dict()
        return dict(payload)

    def _commit_and_refresh(self, db: Session, instance: Any) -> Any:
        db.add(instance)
        db.commit()
        db.refresh(instance)
        return instance

    def create(self, db: Session, payload: Any) -> Any:
        instance = self.model(**self._payload_to_dict(payload))
        return self._commit_and_refresh(db, instance)

    def get(self, db: Session, identifier: Any) -> Any:
        return (
            db.query(self.model)
            .filter(getattr(self.model, self.pk_attr) == identifier)
            .first()
        )

    def list(self, db: Session, skip: int = 0, limit: int = 100) -> Sequence[Any]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def delete(self, db: Session, identifier: Any) -> Optional[Any]:
        instance = self.get(db, identifier)
        if instance is None:
            return None
        db.delete(instance)
        db.commit()
        return instance


sample_repo = Repository(models.samples.Sample, pk_attr="sample_id")
location_repo = Repository(models.locations.Location, pk_attr="location_id")
project_repo = Repository(models.projects.Project, pk_attr="project_id")
shipment_repo = Repository(models.shipments.Shipment)
user_repo = Repository(models.users.User)
score_repo = Repository(models.scores.Score)
document_repo = Repository(models.documents.Document)
request_repo = Repository(models.requests.Request)


# Sample CRUD API -----------------------------------------------------------

def create_sample(db: Session, sample: schemas.samples.SampleCreate):
    if sample.project_id and sample.project_name:
        _ensure_project_exists(db, sample.project_id, sample.project_name)
    return sample_repo.create(db, sample)


def get_sample(db: Session, sample_id: UUID):
    return sample_repo.get(db, sample_id)


def get_samples(db: Session, skip: int = 0, limit: int = 100):
    return sample_repo.list(db, skip, limit)


def delete_sample(db: Session, sample_id: UUID):
    return sample_repo.delete(db, sample_id)


# Location CRUD API ---------------------------------------------------------

def create_location(db: Session, location: schemas.locations.LocationCreate):
    return location_repo.create(db, location)


def get_location(db: Session, location_id: UUID):
    return location_repo.get(db, location_id)


def get_locations(db: Session, skip: int = 0, limit: int = 100):
    return location_repo.list(db, skip, limit)


def delete_location(db: Session, location_id: UUID):
    return location_repo.delete(db, location_id)


# Project CRUD API ----------------------------------------------------------

def create_project(db: Session, project: schemas.projects.ProjectCreate):
    return project_repo.create(db, project)


def get_project(db: Session, project_id: UUID):
    return project_repo.get(db, project_id)


def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return project_repo.list(db, skip, limit)


def delete_project(db: Session, project_id: UUID):
    return project_repo.delete(db, project_id)


def _ensure_project_exists(db: Session, project_id: UUID, project_name: str) -> None:
    """Create a project on-the-fly when imports reference a new identifier."""

    existing = project_repo.get(db, project_id)
    if existing:
        if getattr(existing, "project_name", None) != project_name:
            raise ValueError(
                "Project identifier is already in use by a different project name."
            )
        return

    name_conflict = (
        db.query(models.projects.Project)
        .filter(models.projects.Project.project_name == project_name)
        .first()
    )
    if name_conflict:
        raise ValueError(
            "Project name is already associated with a different identifier."
        )

    payload = schemas.projects.ProjectCreate(
        project_id=project_id,
        project_name=project_name,
        description="Auto-created via sample import",
        project_type="imported",
        created_at=datetime.utcnow().isoformat(),
        owner_id=None,
    )

    project_repo.create(db, payload)


# Shipment CRUD API ---------------------------------------------------------

def create_shipment(db: Session, shipment: schemas.shipments.ShipmentCreate):
    return shipment_repo.create(db, shipment)


def get_shipment(db: Session, shipment_id: UUID):
    return shipment_repo.get(db, shipment_id)


def get_shipments(db: Session, skip: int = 0, limit: int = 100):
    return shipment_repo.list(db, skip, limit)


def delete_shipment(db: Session, shipment_id: UUID):
    return shipment_repo.delete(db, shipment_id)


# User CRUD API -------------------------------------------------------------

def create_user(db: Session, user: schemas.users.UserCreate):
    return user_repo.create(db, user)


def get_user(db: Session, user_id: UUID):
    return user_repo.get(db, user_id)


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return user_repo.list(db, skip, limit)


def delete_user(db: Session, user_id: UUID):
    return user_repo.delete(db, user_id)


# Score CRUD API ------------------------------------------------------------

def create_score(db: Session, score: schemas.scores.ScoreCreate):
    return score_repo.create(db, score)


def get_score(db: Session, score_id: UUID):
    return score_repo.get(db, score_id)


def get_scores(db: Session, skip: int = 0, limit: int = 100):
    return score_repo.list(db, skip, limit)


def delete_score(db: Session, score_id: UUID):
    return score_repo.delete(db, score_id)


# Documents CRUD API --------------------------------------------------------

def create_document(db: Session, document: schemas.documents.DocumentCreate):
    return document_repo.create(db, document)


def get_document(db: Session, document_id: str):
    return document_repo.get(db, document_id)


def get_documents(db: Session, skip: int = 0, limit: int = 100):
    return document_repo.list(db, skip, limit)


def delete_document(db: Session, document_id: str):
    return document_repo.delete(db, document_id)


# Request CRUD API ----------------------------------------------------------

def create_request(db: Session, request: schemas.requests.RequestCreate):
    return request_repo.create(db, request)


def get_request(db: Session, request_id: str):
    return request_repo.get(db, request_id)


def get_requests(db: Session, skip: int = 0, limit: int = 100):
    return request_repo.list(db, skip, limit)


def delete_request(db: Session, request_id: str):
    return request_repo.delete(db, request_id)


# Backwards-compatible aliases ---------------------------------------------

read_score = get_scores
list_scores = get_scores
