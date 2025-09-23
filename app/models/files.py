"""Files and polymorphic links to attach files to many entities."""

from sqlalchemy import Column, ForeignKey, Index, String, Text, BigInteger, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from . import Base


class File(Base):
    __tablename__ = "files"

    filename = Column(String(255), nullable=False)
    mime_type = Column(String(127), nullable=True)
    size_bytes = Column(BigInteger, nullable=True)
    storage_url = Column(Text, unique=True, nullable=False)
    checksum = Column(String(64), index=True, nullable=True)


class FileLink(Base):
    __tablename__ = "file_links"

    file_id = Column(UUID(as_uuid=True), ForeignKey("files.id", ondelete="CASCADE"), index=True, nullable=False)
    target_type = Column(String(32), nullable=False)  # 'sample','aliquot','qc_run','shipment', etc.
    target_id = Column(UUID(as_uuid=True), nullable=False)
    note = Column(String(255), nullable=True)

    __table_args__ = (
        UniqueConstraint("file_id", "target_type", "target_id", name="uq_filelink"),
        Index("ix_filelink_target", "target_type", "target_id"),
    )

