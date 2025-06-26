# seed_test_data.py

from uuid import UUID
from app.db.session import SessionLocal
from app.models import Project, Location
import uuid

def seed_data():
    sample_name = "test sample"
    project_id = uuid.UUID("11111111-1111-1111-1111-111111111111")
    project_name = "test project"
    location_id = uuid.UUID("22222222-2222-2222-2222-222222222222")
    current_location = "test location"
    status = "test status"
    sample_type = "test type"
    benchling_id = "benchling-12345"
    received_date = "2023-10-01"
   
    notes: Optional[str] = None

    with SessionLocal() as db:
        # Check if they already exist
        project = db.query(Project).filter_by(project_id=project_id).first()
        if not project:
            project = Project(
                id=project_id,
                name="Test Project",
                description="For API testing"
            )
            db.add(project)

        location = db.query(Location).filter_by(id=location_id).first()
        if not location:
            location = Location(
                id=location_id,
                name="Freezer A",
                description="Main -80 freezer"
            )
            db.add(location)

        db.commit()
        print("✅ Seeded test data.")

if __name__ == "__main__":
    seed_data()
