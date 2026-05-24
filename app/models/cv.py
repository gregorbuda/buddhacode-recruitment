from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class CV(Base):
    __tablename__ = "cvs"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    blob_url = Column(String(1000), nullable=False)  # URL en Azure Blob Storage
    file_type = Column(String(50))  # PDF, DOCX
    file_size = Column(Integer)  # Tamaño en bytes
    
    # Datos extraídos por Azure Document Intelligence
    extracted_text = Column(Text)
    parsed_data = Column(JSON)  # JSON con datos estructurados extraídos
    
    # Metadata de procesamiento
    is_processed = Column(String(50), default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    processing_error = Column(Text)
    processed_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    candidate = relationship("Candidate", back_populates="cvs")
