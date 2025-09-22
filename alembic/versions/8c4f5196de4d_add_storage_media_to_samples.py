"""add storage_media to samples

Revision ID: 8c4f5196de4d
Revises: b4f08ce908c6
Create Date: 2025-09-22 18:42:33.000000
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "8c4f5196de4d"
down_revision = "b4f08ce908c6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add storage_media column to samples table."""
    op.add_column("samples", sa.Column("storage_media", sa.String(), nullable=True))


def downgrade() -> None:
    """Drop storage_media column from samples table."""
    op.drop_column("samples", "storage_media")

