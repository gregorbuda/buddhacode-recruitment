from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Application(Base):
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    status = Column(String(50), default="APPLIED")  # APPLIED, SCREENING, INTERVIEW, OFFER, ACCEPTED, REJECTED
    source = Column(String(100))  # WEBSITE, LINKEDIN, REFERRAL, etc.
    
    # Scoring automático (calculado por IA)
    match_score = Column(Float)  # 0-100, matching candidato vs job
    ai_summary = Column(Text)  # Resumen generado por Claude API
    
    cover_letter = Column(Text)
    notes = Column(Text)  # Notas del recruiter
    
    applied_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    candidate = relationship("Candidate", back_populates="applications")
    job = relationship("Job", back_populates="applications")
