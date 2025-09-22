"""normalize polymorphic identities

Revision ID: b6be4e608fb1
Revises: 6f8acac9a1f6
Create Date: 2025-09-22 16:02:02.150609
"""

from typing import Sequence, Union

from alembic import op


revision: str = "b6be4e608fb1"
down_revision: Union[str, Sequence[str], None] = "6f8acac9a1f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Ensure polymorphic identity columns use the mapped values."""

    op.execute("UPDATE projects SET project_type = 'project' WHERE project_type IS DISTINCT FROM 'project'")
    op.execute("UPDATE locations SET project_type = 'location' WHERE project_type IS DISTINCT FROM 'location'")
    op.execute("UPDATE samples SET project_type = 'sample' WHERE project_type IS DISTINCT FROM 'sample'")
    op.execute("UPDATE scores SET project_type = 'score' WHERE project_type IS DISTINCT FROM 'score'")
    op.execute("UPDATE shipments SET project_type = 'shipment' WHERE project_type IS DISTINCT FROM 'shipment'")
    op.execute("UPDATE users SET project_type = 'user' WHERE project_type IS DISTINCT FROM 'user'")


def downgrade() -> None:
    """Revert identity fields to NULL to mirror pre-migration behaviour."""

    op.execute("UPDATE projects SET project_type = NULL WHERE project_type = 'project'")
    op.execute("UPDATE locations SET project_type = NULL WHERE project_type = 'location'")
    op.execute("UPDATE samples SET project_type = NULL WHERE project_type = 'sample'")
    op.execute("UPDATE scores SET project_type = NULL WHERE project_type = 'score'")
    op.execute("UPDATE shipments SET project_type = NULL WHERE project_type = 'shipment'")
    op.execute("UPDATE users SET project_type = NULL WHERE project_type = 'user'")
