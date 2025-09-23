"""extend core inventory, QC, events, and experiments

Revision ID: c7a1b2c3d4e5
Revises: 6f8acac9a1f6
Create Date: 2025-09-23 13:15:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "c7a1b2c3d4e5"
down_revision: Union[str, Sequence[str], None] = "6f8acac9a1f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # containers
    op.create_table(
        "containers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("barcode", sa.String(length=128), nullable=True),
        sa.Column("capacity", sa.String(length=32), nullable=True),
        sa.Column("material", sa.String(length=32), nullable=True),
        sa.UniqueConstraint("barcode", name="uq_containers_barcode"),
    )
    op.create_index("ix_containers_barcode", "containers", ["barcode"], unique=False)

    # aliquots
    op.create_table(
        "aliquots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("sample_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("samples.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("container_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("containers.id", ondelete="SET NULL"), nullable=True),
        sa.Column("volume", sa.Float(), nullable=True),
        sa.Column("volume_units", sa.String(length=16), nullable=True),
        sa.Column("concentration", sa.Float(), nullable=True),
        sa.Column("concentration_units", sa.String(length=16), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=True),
    )
    op.create_index("ix_aliquots_sample_id", "aliquots", ["sample_id"], unique=False)
    op.create_index("ix_aliquots_container_id", "aliquots", ["container_id"], unique=False)

    # storage_units
    op.create_table(
        "storage_units",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("storage_units.id", ondelete="CASCADE"), nullable=True),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("kind", sa.String(length=32), nullable=False),
        sa.Column("temp_c", sa.Float(), nullable=True),
    )
    op.create_index("ix_storage_units_parent_id", "storage_units", ["parent_id"], unique=False)

    # storage_positions
    op.create_table(
        "storage_positions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("unit_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("storage_units.id", ondelete="CASCADE"), nullable=False),
        sa.Column("row", sa.Integer(), nullable=False),
        sa.Column("col", sa.Integer(), nullable=False),
        sa.UniqueConstraint("unit_id", "row", "col", name="uq_position_unique"),
    )
    op.create_index("ix_storage_positions_unit_id", "storage_positions", ["unit_id"], unique=False)

    # movements
    op.create_table(
        "movements",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("aliquot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("aliquots.id", ondelete="CASCADE"), nullable=False),
        sa.Column("from_position_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("storage_positions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("to_position_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("storage_positions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("moved_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
    )
    op.create_index("ix_movements_aliquot_id", "movements", ["aliquot_id"], unique=False)

    # experiments
    op.create_table(
        "experiments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("sample_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("samples.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=True),
        sa.Column("benchling_id", sa.String(length=128), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("run_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
    )
    op.create_index("ix_experiments_sample_id", "experiments", ["sample_id"], unique=False)
    op.create_index("ix_experiments_benchling_id", "experiments", ["benchling_id"], unique=False)

    # sample_events
    op.create_table(
        "sample_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("sample_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("samples.id", ondelete="CASCADE"), nullable=True),
        sa.Column("aliquot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("aliquots.id", ondelete="CASCADE"), nullable=True),
        sa.Column("event_type", sa.String(length=32), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("payload", postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.CheckConstraint("sample_id IS NOT NULL OR aliquot_id IS NOT NULL", name="chk_event_target"),
    )
    op.create_index("ix_sample_events_sample_id", "sample_events", ["sample_id"], unique=False)
    op.create_index("ix_sample_events_aliquot_id", "sample_events", ["aliquot_id"], unique=False)
    op.create_index("ix_sample_events_event_type", "sample_events", ["event_type"], unique=False)

    # qc_runs
    op.create_table(
        "qc_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("protocol", sa.String(length=128), nullable=True),
        sa.Column("instrument", sa.String(length=128), nullable=True),
        sa.Column("run_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.Column("run_metadata", postgresql.JSONB(), nullable=True),
    )

    # qc_results
    op.create_table(
        "qc_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("qc_run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("qc_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sample_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("samples.id", ondelete="SET NULL"), nullable=True),
        sa.Column("aliquot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("aliquots.id", ondelete="SET NULL"), nullable=True),
        sa.Column("metric", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Float(), nullable=True),
        sa.Column("units", sa.String(length=32), nullable=True),
        sa.Column("passed", sa.Boolean(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("extra", postgresql.JSONB(), nullable=True),
    )
    op.create_index("ix_qc_results_qc_run_id", "qc_results", ["qc_run_id"], unique=False)
    op.create_index("ix_qc_results_sample_id", "qc_results", ["sample_id"], unique=False)
    op.create_index("ix_qc_results_aliquot_id", "qc_results", ["aliquot_id"], unique=False)

    # files
    op.create_table(
        "files",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=127), nullable=True),
        sa.Column("size_bytes", sa.BigInteger(), nullable=True),
        sa.Column("storage_url", sa.Text(), nullable=False),
        sa.Column("checksum", sa.String(length=64), nullable=True),
        sa.UniqueConstraint("storage_url", name="uq_files_storage_url"),
    )
    op.create_index("ix_files_checksum", "files", ["checksum"], unique=False)

    # file_links
    op.create_table(
        "file_links",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("file_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("files.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_type", sa.String(length=32), nullable=False),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("note", sa.String(length=255), nullable=True),
        sa.UniqueConstraint("file_id", "target_type", "target_id", name="uq_filelink"),
    )
    op.create_index("ix_filelink_target", "file_links", ["target_type", "target_id"], unique=False)

    # request_items (requests table exists with string PK id)
    op.create_table(
        "request_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("request_id", sa.String(), sa.ForeignKey("sample_requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("aliquot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("aliquots.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=True),
        sa.Column("units", sa.String(length=16), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=True),
        sa.UniqueConstraint("request_id", "aliquot_id", name="uq_request_item"),
    )
    op.create_index("ix_request_items_request_id", "request_items", ["request_id"], unique=False)
    op.create_index("ix_request_items_aliquot_id", "request_items", ["aliquot_id"], unique=False)

    # shipment_items
    op.create_table(
        "shipment_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("is_deleted", sa.Boolean(), default=False),
        sa.Column("created_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("updated_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("shipment_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("shipments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("aliquot_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("aliquots.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("shipped_qty", sa.Float(), nullable=True),
        sa.Column("units", sa.String(length=16), nullable=True),
        sa.Column("conditions", sa.String(length=128), nullable=True),
    )
    op.create_index("ix_shipment_items_shipment_id", "shipment_items", ["shipment_id"], unique=False)
    op.create_index("ix_shipment_items_aliquot_id", "shipment_items", ["aliquot_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_shipment_items_aliquot_id", table_name="shipment_items")
    op.drop_index("ix_shipment_items_shipment_id", table_name="shipment_items")
    op.drop_table("shipment_items")

    op.drop_index("ix_request_items_aliquot_id", table_name="request_items")
    op.drop_index("ix_request_items_request_id", table_name="request_items")
    op.drop_table("request_items")

    op.drop_index("ix_filelink_target", table_name="file_links")
    op.drop_table("file_links")

    op.drop_index("ix_files_checksum", table_name="files")
    op.drop_table("files")

    op.drop_index("ix_qc_results_aliquot_id", table_name="qc_results")
    op.drop_index("ix_qc_results_sample_id", table_name="qc_results")
    op.drop_index("ix_qc_results_qc_run_id", table_name="qc_results")
    op.drop_table("qc_results")

    op.drop_table("qc_runs")

    op.drop_index("ix_sample_events_event_type", table_name="sample_events")
    op.drop_index("ix_sample_events_aliquot_id", table_name="sample_events")
    op.drop_index("ix_sample_events_sample_id", table_name="sample_events")
    op.drop_table("sample_events")

    op.drop_index("ix_experiments_benchling_id", table_name="experiments")
    op.drop_index("ix_experiments_sample_id", table_name="experiments")
    op.drop_table("experiments")

    op.drop_index("ix_movements_aliquot_id", table_name="movements")
    op.drop_table("movements")

    op.drop_index("ix_storage_positions_unit_id", table_name="storage_positions")
    op.drop_table("storage_positions")

    op.drop_index("ix_storage_units_parent_id", table_name="storage_units")
    op.drop_table("storage_units")

    op.drop_index("ix_aliquots_container_id", table_name="aliquots")
    op.drop_index("ix_aliquots_sample_id", table_name="aliquots")
    op.drop_table("aliquots")

    op.drop_index("ix_containers_barcode", table_name="containers")
    op.drop_table("containers")
