from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ApplicationBase(BaseModel):
    candidate_id: int
    job_id: int
    source: Optional[str] = None  # WEBSITE, LINKEDIN, REFERRAL
    cover_letter: Optional[str] = None
    notes: Optional[str] = None


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None  # APPLIED, SCREENING, INTERVIEW, OFFER, ACCEPTED, REJECTED
    match_score: Optional[float] = None
    ai_summary: Optional[str] = None
    notes: Optional[str] = None


class ApplicationResponse(ApplicationBase):
    id: int
    status: str
    match_score: Optional[float] = None
    ai_summary: Optional[str] = None
    applied_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ApplicationListResponse(BaseModel):
    applications: List[ApplicationResponse]
    total: int
