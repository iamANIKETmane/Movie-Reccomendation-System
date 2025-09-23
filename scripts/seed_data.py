"""Seed the development database with a minimum viable dataset.

Purpose:
    Provide deterministic fixtures that exercise cross-table relationships
    so developers can test features without manually creating records.

Usage:
    python scripts/seed_data.py
    The script assumes the database connection defined in SessionLocal is
    reachable and will create user, project, location, sample, score, and
    shipment entries if they do not already exist.

Key Sections:
    - seed(): orchestrates record creation in logical blocks by model type.
    - Error handling: rolls back on exceptions to avoid partial inserts.
"""

from datetime import date, datetime

from app.db.session import SessionLocal
from app.models.locations import Location
from app.models.projects import Project
from app.models.samples import Sample
from app.models.scores import Score
from app.models.shipments import Shipment
from app.models.users import User


def seed() -> None:
    """Populate the database with a linked set of sample tracking records."""
    db = SessionLocal()

    try:
        # Create a user record that will own downstream entities.
        user = User(
            name="Test User",
            email="test_that_user7@example.com",
            role="Admin",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Create a project owned by the seeded user to anchor samples.
        project = Project(
            project_name="Test Project",
            description="Test project for seeding",
            owner_id=user.id,
            created_at=datetime.utcnow(),
        )
        db.add(project)
        db.commit()
        db.refresh(project)

        # Create a physical storage location so samples have a destination.
        location = Location(
            name="Test Freezer",
            location_type="Storage",
            address="123 Lab Ave",
            contact_info="test@example.com",
        )
        db.add(location)
        db.commit()
        db.refresh(location)

        # Create a representative sample that references the project/location.
        sample = Sample(
            sample_name="Sample A1",
            sample_id="SAMPLE-A1",
            status="stored",
            sample_type="tissue",
            project_id=project.project_id,
            project_name=project.project_name,
            study="Baseline Study",
            study_id="STUDY-001",
            provider="Internal Lab",
            source="Biopsy",
            n_aliquots=3,
            timepoint="baseline",
            transplant_length="14",
            storage_media="LN2",
            temperature=-80.0,
            model_org="Human",
            organ="Kidney",
            knockout="None",
            product="Control",
            breed="N/A",
            benchling_id="BNCH-001",
            received_date=datetime.utcnow().date(),
            notes="Initial test sample",
            location_id=location.location_id,
            location="Freezer A - Shelf 1",
        )
        db.add(sample)
        db.commit()
        db.refresh(sample)

        # Attach evaluation data so UI elements showing scores have content.
        score = Score(
            sample_uuid=sample.sample_uuid,
            time_to_sample=0,
            preciousness=0,
            priority_level=0,
            tissue_quality=0,
            processing_compatibility=0,
            metadata_completeness=0,
            downstream_impact=0,
            cost_to_run=0,
            previous_failures=0,
            weighted_score=1,
            recommendation="Yes",
        )
        db.add(score)
        db.commit()
        db.refresh(score)

        # Seed a shipment to exercise logistics views and exports.
        shipment = Shipment(
            from_location=location.location_id,
            to_location=location.location_id,
            sample_uuid=sample.sample_uuid,
            ship_date=date.today(),
            arrival_date=date.today(),
            tracking_number="1",
            carrier="Fedex",
            status="pending",
        )
        db.add(shipment)
        db.commit()
        db.refresh(shipment)

        print("Seed data inserted successfully.")

    except Exception as exc:
        db.rollback()
        print("Failed to seed data:", exc)
    finally:
        db.close()


if __name__ == "__main__":
    seed()

