# app/models/samples.py

from sqlalchemy import Column, String
from app.models import Base  # uses BaseModel under the hood

class Sample(Base):
    __tablename__ = 'samples'

    project = Column(String, nullable=False)  # 'blood', 'tissue', etc.
    project_id = Column(String, nullable=True)  # optional general field
    study = Column(String, nullable=True)  # optional general field
    study_id = Column(String, nullable=True)  # optional general field
    transplant_length = Column(String, nullable=True)  # optional general field
    model_org = Column(String, nullable=True)  # optional general field
    Organ = Column(String, nullable=True)  # optional general field
    knockout = Column(String, nullable=True)  # optional general field
    product = Column(String, nullable=True)  # optional general field
    breed = Column(String, nullable=True)  # optional general field
    tissue_type = Column(String, nullable=True)  # optional general field
    provider = Column(String, nullable=True)  # optional general field
    source = Column(String, nullable=True)  # optional general field
    n_aliquots = Column(String, nullable=True)  # optional general field
    timepoint = Column(String, nullable=True)  # optional general field
    location = Column(String, nullable=True)  # optional general field
    temperature = Column(String, nullable=True)  # optional general field
    
    __mapper_args__ = {
        "polymorphic_on": type,
        "polymorphic_identity": "sample",
        "with_polymorphic": "*"
    }


