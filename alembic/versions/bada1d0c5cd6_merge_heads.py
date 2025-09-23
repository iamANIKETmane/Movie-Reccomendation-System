"""merge heads

Revision ID: bada1d0c5cd6
Revises: 07095a5245b6, c7a1b2c3d4e5
Create Date: 2025-09-23 13:09:12.500933

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bada1d0c5cd6'
down_revision: Union[str, Sequence[str], None] = ('07095a5245b6', 'c7a1b2c3d4e5')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
