# seed_data.py

from app.db.session import SessionLocal
from app.models.users import User
from app.models.projects import Project
from app.models.locations import Location
from app.models.samples import Sample
from app.models.scores import Score
from app.models.shipments import Shipment
from datetime import date
import uuid
from datetime import datetime

def seed():
    db = SessionLocal()

    try:
        # Create a user
        user = User(
            name="Test User",
            email="testuser@example.com",
            role="Admin"
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Create a project owned by the user
        project = Project(
            project_name="Test Project",
            description="Test project for seeding",
            owner_id=user.id,
            created_at=datetime.utcnow()
        )
        db.add(project)
        db.commit()
        db.refresh(project)

        # Create a location
        location = Location(
            name="Test Freezer",
            type="Storage",
            address="123 Lab Ave",
            contact_info="test@example.com"
        )
        db.add(location)
        db.commit()
        db.refresh(location)

        # Create a sample
        sample = Sample(
            sample_name="Sample A1",
            status="stored",
            sample_type="tissue",
            benchling_id="BNCH-001",
            received_date=datetime.utcnow().date(),
            current_location=location.id,
            notes="Initial test sample"
        )

        db.add(location)
        db.commit()
        db.refresh(location)
        
        # Create a score
        score = Score(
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
            recommendation='Yes'
        )
        db.add(score)
        db.commit()
        db.refresh(score)
        
        # Create a shipment
        shipment = Shipment(
            from_location = uuid.uuid4(),
            to_location = uuid.uuid4(),
            ship_date = date.today(),
            arrival_date = date.today(),
            tracking_number = "1",
            carrier = "Fedex",
            status = "pending"
        )
        db.add(shipment)
        db.commit()
        db.refresh(shipment)

        print("✅ Seed data inserted successfully.")

    except Exception as e:
        db.rollback()
        print("❌ Failed to seed data:", e)
    finally:
        db.close()

if __name__ == "__main__":
    seed()
