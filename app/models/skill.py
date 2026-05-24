from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    category = Column(String(50), nullable=False)  # TECHNICAL, SOFT_SKILL, LANGUAGE, CERTIFICATION, TOOL
    description = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    job_skills = relationship("JobSkill", back_populates="skill")
    candidate_skills = relationship("CandidateSkill", back_populates="skill")
