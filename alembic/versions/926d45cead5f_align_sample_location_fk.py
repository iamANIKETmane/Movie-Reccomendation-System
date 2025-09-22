"""align sample location fk

Revision ID: 926d45cead5f
Revises: 4f06421e9c39
Create Date: 2025-09-22 15:34:29.683667
"""

from typing import Sequence, Union

from alembic import op


revision: str = "926d45cead5f"
down_revision: Union[str, Sequence[str], None] = "4f06421e9c39"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Point samples.location_id FK at locations.location_id."""

    # Ensure every location exposes a public identifier. Older rows may still rely
    # on the surrogate primary key (locations.id).
    op.execute("UPDATE locations SET location_id = id WHERE location_id IS NULL")

    op.drop_constraint("samples_location_id_fkey", "samples", type_="foreignkey")

    # Rewrite samples that reference locations.id to use the public identifier instead.
    op.execute(
        """
        UPDATE samples
        SET location_id = locations.location_id
        FROM locations
        WHERE samples.location_id = locations.id
        """
    )

    # When only the location name is present, recover a deterministic match where
    # the name is unique across all locations.
    op.execute(
        """
        WITH unique_locations AS (
            SELECT name
            FROM locations
            WHERE name IS NOT NULL
            GROUP BY name
            HAVING COUNT(*) = 1
        ),
        name_matches AS (
            SELECT s.id AS sample_id, l.location_id
            FROM samples AS s
            JOIN locations AS l ON s.location = l.name
            WHERE s.location_id IS NULL
              AND l.name IN (SELECT name FROM unique_locations)
        )
        UPDATE samples AS s
        SET location_id = name_matches.location_id
        FROM name_matches
        WHERE s.id = name_matches.sample_id
        """
    )

    # Any dangling references should be nulled so the new constraint can be applied
    # without violating integrity.
    op.execute(
        """
        UPDATE samples AS s
        SET location_id = NULL
        WHERE location_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM locations AS l WHERE l.location_id = s.location_id
          )
        """
    )

    op.create_foreign_key(
        "samples_location_id_fkey",
        "samples",
        "locations",
        ["location_id"],
        ["location_id"],
    )


def downgrade() -> None:
    """Restore samples.location_id FK to locations.id."""

    op.drop_constraint("samples_location_id_fkey", "samples", type_="foreignkey")

    op.execute(
        """
        UPDATE samples
        SET location_id = locations.id
        FROM locations
        WHERE samples.location_id = locations.location_id
        """
    )

    op.create_foreign_key(
        "samples_location_id_fkey",
        "samples",
        "locations",
        ["location_id"],
        ["id"],
    )
