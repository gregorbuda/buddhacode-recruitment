from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class CandidateBase(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    years_experience: Optional[int] = None
    current_position: Optional[str] = None
    current_company: Optional[str] = None
    expected_salary: Optional[int] = None
    availability: Optional[str] = None  # IMMEDIATE, 2_WEEKS, 1_MONTH
    status: Optional[str] = "NEW"  # NEW, SCREENING, INTERVIEWING, OFFER, HIRED, REJECTED


class CandidateCreate(CandidateBase):
    pass


class CandidateUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    summary: Optional[str] = None
    years_experience: Optional[int] = None
    current_position: Optional[str] = None
    current_company: Optional[str] = None
    expected_salary: Optional[int] = None
    availability: Optional[str] = None
    status: Optional[str] = None


class CandidateResponse(CandidateBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CandidateListResponse(BaseModel):
    candidates: List[CandidateResponse]
    total: int
