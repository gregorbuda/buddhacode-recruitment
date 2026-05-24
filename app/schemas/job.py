from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class JobBase(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    job_type: Optional[str] = None  # FULL_TIME, PART_TIME, CONTRACT, REMOTE
    seniority_level: Optional[str] = None  # JUNIOR, MID, SENIOR, LEAD, MANAGER
    description: str
    responsibilities: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = "USD"
    status: Optional[str] = "OPEN"  # DRAFT, OPEN, PAUSED, CLOSED, FILLED
    is_remote: Optional[bool] = False


class JobCreate(JobBase):
    created_by: int  # User ID


class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    job_type: Optional[str] = None
    seniority_level: Optional[str] = None
    description: Optional[str] = None
    responsibilities: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    status: Optional[str] = None
    is_remote: Optional[bool] = None


class JobResponse(JobBase):
    id: int
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    jobs: List[JobResponse]
    total: int
