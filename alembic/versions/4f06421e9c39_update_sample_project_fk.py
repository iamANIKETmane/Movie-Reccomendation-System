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

    # Ensure every project exposes its external identifier.  Older rows may
    # have relied on the surrogate primary key instead of project_id.
    op.execute(
        "UPDATE projects SET project_id = id WHERE project_id IS NULL"
    )

    op.drop_constraint("samples_project_id_fkey", "samples", type_="foreignkey")

    # Align existing sample rows so they reference the public project_id.
    op.execute(
        "UPDATE samples SET project_id = projects.project_id "
        "FROM projects WHERE samples.project_id = projects.id"
    )

    # For legacy rows where the project was referenced only by name, try to recover a
    # deterministic foreign key using that name.  We deliberately restrict updates to
    # samples that have a single matching project name to avoid ambiguities.
    op.execute(
        """
        WITH unique_name_projects AS (
            SELECT project_name
            FROM projects
            GROUP BY project_name
            HAVING COUNT(*) = 1
        ),
        name_matches AS (
            SELECT
                s.id AS sample_id,
                p.project_id
            FROM samples AS s
            JOIN projects AS p ON s.project_name = p.project_name
            WHERE p.project_name IN (SELECT project_name FROM unique_name_projects)
              AND NOT EXISTS (
                  SELECT 1 FROM projects WHERE project_id = s.project_id
              )
        )
        UPDATE samples AS s
        SET project_id = name_matches.project_id
        FROM name_matches
        WHERE s.id = name_matches.sample_id
        """
    )

    # Any remaining samples still point to a project identifier that no longer exists.
    # Null them out so the new constraint can be created without violating integrity.
    op.execute(
        """
        UPDATE samples AS s
        SET project_id = NULL
        WHERE project_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM projects AS p WHERE p.project_id = s.project_id
          )
        """
    )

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
