"""align score and shipment foreign keys

Revision ID: 6f8acac9a1f6
Revises: 926d45cead5f
Create Date: 2025-09-22 15:51:07.964930
"""

from typing import Sequence, Union

from alembic import op


revision: str = "6f8acac9a1f6"
down_revision: Union[str, Sequence[str], None] = "926d45cead5f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Realign downstream FKs with the public sample/location identifiers."""

    # Scores now reference samples.sample_id.
    op.drop_constraint("scores_sample_id_fkey", "scores", type_="foreignkey")
    op.execute(
        """
        UPDATE scores
        SET sample_id = samples.sample_id
        FROM samples
        WHERE scores.sample_id = samples.id
        """
    )
    op.execute(
        """
        UPDATE scores AS sc
        SET sample_id = NULL
        WHERE sample_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM samples AS s WHERE s.sample_id = sc.sample_id
          )
        """
    )
    op.create_foreign_key(
        "scores_sample_id_fkey",
        "scores",
        "samples",
        ["sample_id"],
        ["sample_id"],
    )

    # Shipments reference sample/location public identifiers as well.
    op.drop_constraint("shipments_sample_id_fkey", "shipments", type_="foreignkey")
    op.execute(
        """
        UPDATE shipments
        SET sample_id = samples.sample_id
        FROM samples
        WHERE shipments.sample_id = samples.id
        """
    )
    op.execute(
        """
        UPDATE shipments AS sh
        SET sample_id = NULL
        WHERE sample_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM samples AS s WHERE s.sample_id = sh.sample_id
          )
        """
    )

    op.execute(
        """
        UPDATE shipments
        SET from_location = loc.location_id
        FROM locations AS loc
        WHERE shipments.from_location = loc.id
        """
    )
    op.execute(
        """
        UPDATE shipments
        SET to_location = loc.location_id
        FROM locations AS loc
        WHERE shipments.to_location = loc.id
        """
    )
    op.execute(
        """
        UPDATE shipments AS sh
        SET from_location = NULL
        WHERE from_location IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM locations AS loc WHERE loc.location_id = sh.from_location
          )
        """
    )
    op.execute(
        """
        UPDATE shipments AS sh
        SET to_location = NULL
        WHERE to_location IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM locations AS loc WHERE loc.location_id = sh.to_location
          )
        """
    )

    op.create_foreign_key(
        "shipments_sample_id_fkey",
        "shipments",
        "samples",
        ["sample_id"],
        ["sample_id"],
    )
    op.create_foreign_key(
        "shipments_from_location_fkey",
        "shipments",
        "locations",
        ["from_location"],
        ["location_id"],
    )
    op.create_foreign_key(
        "shipments_to_location_fkey",
        "shipments",
        "locations",
        ["to_location"],
        ["location_id"],
    )


def downgrade() -> None:
    """Revert foreign keys back to surrogate identifiers."""

    op.drop_constraint("shipments_to_location_fkey", "shipments", type_="foreignkey")
    op.drop_constraint("shipments_from_location_fkey", "shipments", type_="foreignkey")
    op.drop_constraint("shipments_sample_id_fkey", "shipments", type_="foreignkey")

    op.execute(
        """
        UPDATE shipments
        SET sample_id = samples.id
        FROM samples
        WHERE shipments.sample_id = samples.sample_id
        """
    )
    op.create_foreign_key(
        "shipments_sample_id_fkey",
        "shipments",
        "samples",
        ["sample_id"],
        ["id"],
    )

    op.execute(
        """
        UPDATE shipments
        SET from_location = loc.id
        FROM locations AS loc
        WHERE shipments.from_location = loc.location_id
        """
    )
    op.execute(
        """
        UPDATE shipments
        SET to_location = loc.id
        FROM locations AS loc
        WHERE shipments.to_location = loc.location_id
        """
    )

    op.drop_constraint("scores_sample_id_fkey", "scores", type_="foreignkey")
    op.execute(
        """
        UPDATE scores
        SET sample_id = samples.id
        FROM samples
        WHERE scores.sample_id = samples.sample_id
        """
    )
    op.create_foreign_key(
        "scores_sample_id_fkey",
        "scores",
        "samples",
        ["sample_id"],
        ["id"],
    )
