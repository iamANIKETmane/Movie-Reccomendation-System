"""Endpoints for files and file links."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app import crud
from app.schemas.files import File, FileCreate, FileLink, FileLinkCreate


router = APIRouter(prefix="/files", tags=["files"])


@router.get("/", response_model=List[File])
def list_files(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_files(db, skip, limit)


@router.post("/", response_model=File)
def create_file(payload: FileCreate, db: Session = Depends(get_db)):
    return crud.create_file(db, payload)


@router.get("/links", response_model=List[FileLink])
def list_file_links(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_file_links(db, skip, limit)


@router.post("/links", response_model=FileLink)
def create_file_link(payload: FileLinkCreate, db: Session = Depends(get_db)):
    return crud.create_file_link(db, payload)

