"""update sample project fk

Revision ID: 4f06421e9c39
Revises: 8c4f5196de4d
Create Date: 2025-09-22 19:11:24.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "4f06421e9c39"
down_revision = "8c4f5196de4d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Point sample.project_id foreign key to projects.project_id."""

    op.drop_constraint("samples_project_id_fkey", "samples", type_="foreignkey")
    op.create_foreign_key(
        "samples_project_id_fkey",
        "samples",
        "projects",
        ["project_id"],
        ["project_id"],
    )


def downgrade() -> None:
    """Restore foreign key to projects.id."""

    op.drop_constraint("samples_project_id_fkey", "samples", type_="foreignkey")
    op.create_foreign_key(
        "samples_project_id_fkey",
        "samples",
        "projects",
        ["project_id"],
        ["id"],
    )

