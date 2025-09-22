"""separate sample uuid and public id

Revision ID: 07095a5245b6
Revises: b6be4e608fb1
Create Date: 2025-09-22 16:37:40.384784
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "07095a5245b6"
down_revision: Union[str, Sequence[str], None] = "b6be4e608fb1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Split public sample IDs from internal UUIDs."""

    # Rename the existing UUID column to sample_uuid for clarity.
    op.alter_column("samples", "sample_id", new_column_name="sample_uuid")

    # Add the new user-facing sample_id column (string) and backfill from the
    # UUID values so existing records remain addressable.
    op.add_column("samples", sa.Column("sample_id", sa.String(), nullable=True))
    op.execute("UPDATE samples SET sample_id = sample_uuid::text")
    op.alter_column("samples", "sample_id", existing_type=sa.String(), nullable=False)
    op.create_unique_constraint("uq_samples_sample_id", "samples", ["sample_id"])

    # Scores table: update FK to reference samples.sample_uuid.
    op.drop_constraint("scores_sample_id_fkey", "scores", type_="foreignkey")
    op.alter_column("scores", "sample_id", new_column_name="sample_uuid")
    op.create_foreign_key(
        "scores_sample_uuid_fkey",
        "scores",
        "samples",
        ["sample_uuid"],
        ["sample_uuid"],
    )

    # Shipments table: same adjustment for the sample reference.
    op.drop_constraint("shipments_sample_id_fkey", "shipments", type_="foreignkey")
    op.alter_column("shipments", "sample_id", new_column_name="sample_uuid")
    op.create_foreign_key(
        "shipments_sample_uuid_fkey",
        "shipments",
        "samples",
        ["sample_uuid"],
        ["sample_uuid"],
    )


def downgrade() -> None:
    """Recombine user/public identifiers back into a single column."""

    # Shipments: drop new constraint, restore old column name and FK.
    op.drop_constraint("shipments_sample_uuid_fkey", "shipments", type_="foreignkey")
    op.alter_column("shipments", "sample_uuid", new_column_name="sample_id")
    op.create_foreign_key(
        "shipments_sample_id_fkey",
        "shipments",
        "samples",
        ["sample_id"],
        ["sample_id"],
    )

    # Scores: drop new constraint, restore old column name and FK.
    op.drop_constraint("scores_sample_uuid_fkey", "scores", type_="foreignkey")
    op.alter_column("scores", "sample_uuid", new_column_name="sample_id")
    op.create_foreign_key(
        "scores_sample_id_fkey",
        "scores",
        "samples",
        ["sample_id"],
        ["sample_id"],
    )

    # Samples: drop unique constraint, drop string column, rename UUID column back.
    op.drop_constraint("uq_samples_sample_id", "samples", type_="unique")
    op.drop_column("samples", "sample_id")
    op.alter_column("samples", "sample_uuid", new_column_name="sample_id")
