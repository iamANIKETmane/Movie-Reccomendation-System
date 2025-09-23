"""Pydantic schemas for Files and FileLinks."""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class FileBase(BaseModel):
    filename: str
    mime_type: Optional[str] = None
    size_bytes: Optional[int] = None
    storage_url: str
    checksum: Optional[str] = None


class FileCreate(FileBase):
    pass


class File(FileBase):
    id: UUID

    class Config:
        from_attributes = True


class FileLinkBase(BaseModel):
    file_id: UUID
    target_type: str
    target_id: UUID
    note: Optional[str] = None


class FileLinkCreate(FileLinkBase):
    pass


class FileLink(FileLinkBase):
    id: UUID

    class Config:
        from_attributes = True

