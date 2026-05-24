from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class JobRequirement(Base):
    __tablename__ = "job_requirements"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    requirement_type = Column(String(50), nullable=False)  # MUST_HAVE, NICE_TO_HAVE, PREFERRED
    description = Column(Text, nullable=False)
    order = Column(Integer, default=0)  # Para ordenar requisitos
    
    # Relationships
    job = relationship("Job", back_populates="requirements")
