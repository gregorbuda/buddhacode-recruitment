from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.application import Application
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationUpdate, ApplicationResponse, ApplicationListResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crear una nueva aplicación"""
    db_application = Application(**application.model_dump())
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    
    return db_application


@router.get("/")
def get_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    job_id: Optional[int] = None,
    candidate_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener lista de aplicaciones con paginación y datos completos"""
    from app.models.candidate import Candidate
    from app.models.job import Job
    
    query = db.query(Application)
    
    if status:
        query = query.filter(Application.status == status)
    
    if job_id:
        query = query.filter(Application.job_id == job_id)
    
    if candidate_id:
        query = query.filter(Application.candidate_id == candidate_id)
    
    total = query.count()
    applications = query.order_by(Application.id.desc()).offset(skip).limit(limit).all()
    
    # Enriquecer con datos de candidato y vacante
    result = []
    for app in applications:
        candidate = db.query(Candidate).filter(Candidate.id == app.candidate_id).first()
        job = db.query(Job).filter(Job.id == app.job_id).first()
        
        app_dict = {
            "id": app.id,
            "candidate_id": app.candidate_id,
            "candidate_name": candidate.full_name if candidate else "Unknown",
            "candidate_email": candidate.email if candidate else "Unknown",
            "job_id": app.job_id,
            "job_title": job.title if job else "Unknown",
            "job_company": job.company if job else "Unknown",
            "status": app.status,
            "match_score": app.match_score,
            "ai_summary": app.ai_summary,
            "source": app.source,
            "cover_letter": app.cover_letter,
            "notes": app.notes,
            "applied_at": app.applied_at,
            "updated_at": app.updated_at
        }
        result.append(app_dict)
    
    return {"applications": result, "total": total}


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener una aplicación por ID"""
    application = db.query(Application).filter(Application.id == application_id).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    return application


@router.put("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    application_update: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Actualizar una aplicación"""
    db_application = db.query(Application).filter(Application.id == application_id).first()
    
    if not db_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    update_data = application_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_application, field, value)
    
    db.commit()
    db.refresh(db_application)
    
    return db_application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Eliminar una aplicación"""
    db_application = db.query(Application).filter(Application.id == application_id).first()
    
    if not db_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    db.delete(db_application)
    db.commit()
    
    return None