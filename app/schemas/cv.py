from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class CVUploadResponse(BaseModel):
    id: int
    candidate_id: int
    filename: str
    blob_url: str
    file_type: str
    file_size: int
    is_processed: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class CVResponse(BaseModel):
    id: int
    candidate_id: int
    filename: str
    blob_url: str
    file_type: str
    file_size: int
    extracted_text: Optional[str] = None
    parsed_data: Optional[Dict[str, Any]] = None
    is_processed: str
    processing_error: Optional[str] = None
    processed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
