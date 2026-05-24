from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    job_type = Column(String(50))  # FULL_TIME, PART_TIME, CONTRACT, REMOTE
    seniority_level = Column(String(50))  # JUNIOR, MID, SENIOR, LEAD, MANAGER
    
    description = Column(Text, nullable=False)
    responsibilities = Column(Text)
    
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    salary_currency = Column(String(10), default="USD")
    
    status = Column(String(50), default="OPEN")  # DRAFT, OPEN, PAUSED, CLOSED, FILLED
    is_remote = Column(Boolean, default=False)
    
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True))
    
    # Relationships
    requirements = relationship("JobRequirement", back_populates="job")
    skills = relationship("JobSkill", back_populates="job")
    applications = relationship("Application", back_populates="job")
