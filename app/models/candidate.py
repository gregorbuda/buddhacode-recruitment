from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Candidate(Base):
    __tablename__ = "candidates"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(50))
    location = Column(String(255))
    linkedin_url = Column(String(500))
    github_url = Column(String(500))
    portfolio_url = Column(String(500))
    summary = Column(Text)  # Resumen profesional extraído del CV
    years_experience = Column(Integer)
    current_position = Column(String(255))
    current_company = Column(String(255))
    expected_salary = Column(Integer)
    availability = Column(String(50))  # IMMEDIATE, 2_WEEKS, 1_MONTH, etc.
    status = Column(String(50), default="NEW")  # NEW, SCREENING, INTERVIEWING, OFFER, HIRED, REJECTED
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    cvs = relationship("CV", back_populates="candidate")
    skills = relationship("CandidateSkill", back_populates="candidate")
    applications = relationship("Application", back_populates="candidate")
