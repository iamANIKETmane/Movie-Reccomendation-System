"""Centralized CRUD helpers for the SampleDatabase domain models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence
from uuid import UUID

from sqlalchemy.orm import Session

from uuid import uuid4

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


sample_repo = Repository(models.samples.Sample, pk_attr="sample_uuid")
location_repo = Repository(models.locations.Location, pk_attr="location_id")
project_repo = Repository(models.projects.Project, pk_attr="project_id")
shipment_repo = Repository(models.shipments.Shipment)
user_repo = Repository(models.users.User)
score_repo = Repository(models.scores.Score)
document_repo = Repository(models.documents.Document)
request_repo = Repository(models.requests.Request)

# New repositories
experiment_repo = Repository(models.experiments.Experiment)
container_repo = Repository(models.containers.Container)
aliquot_repo = Repository(models.aliquots.Aliquot)
storage_unit_repo = Repository(models.storage.StorageUnit)
storage_position_repo = Repository(models.storage.StoragePosition)
movement_repo = Repository(models.storage.Movement)
sample_event_repo = Repository(models.sample_events.SampleEvent)
qc_run_repo = Repository(models.qc.QcRun)
qc_result_repo = Repository(models.qc.QcResult)
file_repo = Repository(models.files.File)
file_link_repo = Repository(models.files.FileLink)
request_item_repo = Repository(models.request_items.RequestItem)
shipment_item_repo = Repository(models.shipment_items.ShipmentItem)


# Sample CRUD API -----------------------------------------------------------

def create_sample(db: Session, sample: schemas.samples.SampleCreate):
    payload = sample.model_dump()

    project_id = payload.get("project_id")
    project_name = payload.get("project_name")
    if project_name:
        payload["project_id"] = _ensure_project_exists(
            db, project_id=project_id, project_name=project_name
        )

    location_id = payload.get("location_id")
    location_name = payload.get("location")
    if location_id or location_name:
        payload["location_id"] = _ensure_location_exists(
            db,
            location_id=location_id,
            location_name=location_name,
        )

    sample_uuid = payload.get("sample_uuid")
    if sample_uuid:
        existing_sample = sample_repo.get(db, sample_uuid)
        if existing_sample:
            update_payload = payload.copy()
            update_payload.pop("id", None)
            update_payload.pop("sample_uuid", None)

            for field, value in update_payload.items():
                setattr(existing_sample, field, value)

            db.commit()
            db.refresh(existing_sample)
            return existing_sample

    # Fallback to matching by user-specified sample_id string
    sample_code = payload.get("sample_id")
    if sample_code:
        existing_by_code = (
            db.query(models.samples.Sample)
            .filter(models.samples.Sample.sample_id == sample_code)
            .first()
        )
        if existing_by_code:
            update_payload = payload.copy()
            update_payload.pop("id", None)
            update_payload.pop("sample_uuid", None)

            for field, value in update_payload.items():
                setattr(existing_by_code, field, value)

            db.commit()
            db.refresh(existing_by_code)
            return existing_by_code

    payload.setdefault("sample_uuid", uuid4())
    return sample_repo.create(db, payload)


def get_sample(db: Session, sample_uuid: UUID):
    return sample_repo.get(db, sample_uuid)


def get_samples(db: Session, skip: int = 0, limit: int = 100):
    return sample_repo.list(db, skip, limit)


def delete_sample(db: Session, sample_uuid: UUID):
    return sample_repo.delete(db, sample_uuid)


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


def _ensure_project_exists(
    db: Session,
    *,
    project_id: Optional[UUID],
    project_name: str,
) -> UUID:
    """Create or reconcile project references used during sample imports."""

    if project_id:
        existing = project_repo.get(db, project_id)
        if existing:
            if getattr(existing, "project_name", None) not in (None, project_name):
                raise ValueError(
                    "Project identifier is already in use by a different project name."
                )
            return existing.project_id

    existing_by_name = (
        db.query(models.projects.Project)
        .filter(models.projects.Project.project_name == project_name)
        .first()
    )
    if existing_by_name:
        return existing_by_name.project_id

    payload = schemas.projects.ProjectCreate(
        project_id=project_id or uuid4(),
        project_name=project_name,
        description="Auto-created via sample import",
        project_type="project",
        created_at=datetime.utcnow().isoformat(),
        owner_id=None,
    )

    created = project_repo.create(db, payload)
    return created.project_id


def _ensure_location_exists(
    db: Session,
    *,
    location_id: Optional[UUID],
    location_name: Optional[str],
) -> Optional[UUID]:
    """Create or reconcile a location reference used by sample imports."""

    if location_id:
        existing = location_repo.get(db, location_id)
        if existing:
            if location_name and getattr(existing, "name", None) not in (None, location_name):
                raise ValueError(
                    "Location identifier is already associated with a different name."
                )
            return existing.location_id

    if location_name:
        existing_by_name = (
            db.query(models.locations.Location)
            .filter(models.locations.Location.name == location_name)
            .first()
        )
        if existing_by_name:
            return existing_by_name.location_id

    if not location_id and not location_name:
        return None

    payload = schemas.locations.LocationCreate(
        location_id=location_id or uuid4(),
        name=location_name or "Unspecified Location",
        location_type="Storage",
        project_type="location",
    )
    created = location_repo.create(db, payload)
    return created.location_id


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


# Experiments CRUD ----------------------------------------------------------

def create_experiment(db: Session, experiment: schemas.experiments.ExperimentCreate):
    return experiment_repo.create(db, experiment)


def get_experiment(db: Session, experiment_id: UUID):
    return experiment_repo.get(db, experiment_id)


def get_experiments(db: Session, skip: int = 0, limit: int = 100):
    return experiment_repo.list(db, skip, limit)


def delete_experiment(db: Session, experiment_id: UUID):
    return experiment_repo.delete(db, experiment_id)


# Containers CRUD -----------------------------------------------------------

def create_container(db: Session, container: schemas.containers.ContainerCreate):
    return container_repo.create(db, container)


def get_container(db: Session, container_id: UUID):
    return container_repo.get(db, container_id)


def get_containers(db: Session, skip: int = 0, limit: int = 100):
    return container_repo.list(db, skip, limit)


def delete_container(db: Session, container_id: UUID):
    return container_repo.delete(db, container_id)


# Aliquots CRUD -------------------------------------------------------------

def create_aliquot(db: Session, aliquot: schemas.aliquots.AliquotCreate):
    return aliquot_repo.create(db, aliquot)


def get_aliquot(db: Session, aliquot_id: UUID):
    return aliquot_repo.get(db, aliquot_id)


def get_aliquots(db: Session, skip: int = 0, limit: int = 100):
    return aliquot_repo.list(db, skip, limit)


def delete_aliquot(db: Session, aliquot_id: UUID):
    return aliquot_repo.delete(db, aliquot_id)


# Storage CRUD --------------------------------------------------------------

def create_storage_unit(db: Session, unit: schemas.storage.StorageUnitCreate):
    return storage_unit_repo.create(db, unit)


def get_storage_unit(db: Session, unit_id: UUID):
    return storage_unit_repo.get(db, unit_id)


def get_storage_units(db: Session, skip: int = 0, limit: int = 100):
    return storage_unit_repo.list(db, skip, limit)


def create_storage_position(db: Session, pos: schemas.storage.StoragePositionCreate):
    return storage_position_repo.create(db, pos)


def get_storage_positions(db: Session, skip: int = 0, limit: int = 100):
    return storage_position_repo.list(db, skip, limit)


def create_movement(db: Session, movement: schemas.storage.MovementCreate):
    return movement_repo.create(db, movement)


def get_movements(db: Session, skip: int = 0, limit: int = 100):
    return movement_repo.list(db, skip, limit)


# Sample Events CRUD --------------------------------------------------------

def create_sample_event(db: Session, event: schemas.sample_events.SampleEventCreate):
    return sample_event_repo.create(db, event)


def get_sample_events(db: Session, skip: int = 0, limit: int = 100):
    return sample_event_repo.list(db, skip, limit)


# QC CRUD -------------------------------------------------------------------

def create_qc_run(db: Session, run: schemas.qc.QcRunCreate):
    return qc_run_repo.create(db, run)


def get_qc_runs(db: Session, skip: int = 0, limit: int = 100):
    return qc_run_repo.list(db, skip, limit)


def create_qc_result(db: Session, result: schemas.qc.QcResultCreate):
    return qc_result_repo.create(db, result)


def get_qc_results(db: Session, skip: int = 0, limit: int = 100):
    return qc_result_repo.list(db, skip, limit)


# Files CRUD ----------------------------------------------------------------

def create_file(db: Session, file: schemas.files.FileCreate):
    return file_repo.create(db, file)


def get_files(db: Session, skip: int = 0, limit: int = 100):
    return file_repo.list(db, skip, limit)


def create_file_link(db: Session, link: schemas.files.FileLinkCreate):
    return file_link_repo.create(db, link)


def get_file_links(db: Session, skip: int = 0, limit: int = 100):
    return file_link_repo.list(db, skip, limit)


# Request/Shipment Items CRUD ----------------------------------------------

def create_request_item(db: Session, item: schemas.request_items.RequestItemCreate):
    return request_item_repo.create(db, item)


def get_request_items(db: Session, skip: int = 0, limit: int = 100):
    return request_item_repo.list(db, skip, limit)


def create_shipment_item(db: Session, item: schemas.shipment_items.ShipmentItemCreate):
    return shipment_item_repo.create(db, item)


def get_shipment_items(db: Session, skip: int = 0, limit: int = 100):
    return shipment_item_repo.list(db, skip, limit)


# Additional single-item helpers to satisfy generic import expectations ------

def get_file(db: Session, file_id: UUID):
    return file_repo.get(db, file_id)


def delete_file(db: Session, file_id: UUID):
    return file_repo.delete(db, file_id)


def get_request_item(db: Session, item_id: UUID):
    return request_item_repo.get(db, item_id)


def delete_request_item(db: Session, item_id: UUID):
    return request_item_repo.delete(db, item_id)


def get_shipment_item(db: Session, item_id: UUID):
    return shipment_item_repo.get(db, item_id)


def delete_shipment_item(db: Session, item_id: UUID):
    return shipment_item_repo.delete(db, item_id)


def get_sample_event(db: Session, event_id: UUID):
    return sample_event_repo.get(db, event_id)


def delete_sample_event(db: Session, event_id: UUID):
    return sample_event_repo.delete(db, event_id)
