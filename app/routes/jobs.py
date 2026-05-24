from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.models.job import Job
from app.models.job_skill import JobSkill
from app.models.skill import Skill
from app.models.user import User
from app.schemas.job import JobCreate, JobUpdate, JobResponse, JobListResponse
from app.dependencies import get_current_user
from pydantic import BaseModel

router = APIRouter(prefix="/jobs", tags=["Jobs"])


# Schema para agregar skill a job
class AddSkillToJob(BaseModel):
    skill_id: int
    proficiency_level: str = "INTERMEDIATE"  # BASIC, INTERMEDIATE, ADVANCED, EXPERT
    is_required: bool = True
    years_required: int = 0


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    job: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Crear una nueva vacante"""
    db_job = Job(**job.model_dump())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    return db_job


@router.get("/", response_model=JobListResponse)
def get_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = None,
    company: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener lista de vacantes con paginación"""
    query = db.query(Job)
    
    if status:
        query = query.filter(Job.status == status)
    
    if company:
        query = query.filter(Job.company.ilike(f"%{company}%"))
    
    total = query.count()
    jobs = query.order_by(Job.id).offset(skip).limit(limit).all()
    
    return {"jobs": jobs, "total": total}


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener una vacante por ID"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return job


@router.put("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_update: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Actualizar una vacante"""
    db_job = db.query(Job).filter(Job.id == job_id).first()
    
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    update_data = job_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_job, field, value)
    
    db.commit()
    db.refresh(db_job)
    
    return db_job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Eliminar una vacante"""
    db_job = db.query(Job).filter(Job.id == job_id).first()
    
    if not db_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    db.delete(db_job)
    db.commit()
    
    return None


@router.post("/{job_id}/skills", status_code=status.HTTP_201_CREATED)
def add_skill_to_job(
    job_id: int,
    skill_data: AddSkillToJob,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Agregar una skill requerida a una vacante"""
    # Verificar que el job existe
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Verificar que la skill existe
    skill = db.query(Skill).filter(Skill.id == skill_data.skill_id).first()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found"
        )
    
    # Verificar que no esté ya agregada
    existing = db.query(JobSkill).filter(
        JobSkill.job_id == job_id,
        JobSkill.skill_id == skill_data.skill_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skill already added to this job"
        )
    
    # Crear la asociación
    job_skill = JobSkill(
        job_id=job_id,
        skill_id=skill_data.skill_id,
        proficiency_level=skill_data.proficiency_level,
        is_required=skill_data.is_required,
        years_required=skill_data.years_required
    )
    
    db.add(job_skill)
    db.commit()
    db.refresh(job_skill)
    
    return {
        "id": job_skill.id,
        "job_id": job_skill.job_id,
        "skill_id": job_skill.skill_id,
        "skill_name": skill.name,
        "proficiency_level": job_skill.proficiency_level,
        "is_required": job_skill.is_required,
        "years_required": job_skill.years_required
    }


@router.get("/{job_id}/skills")
def get_job_skills(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener todas las skills requeridas para una vacante"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    job_skills = db.query(JobSkill).filter(JobSkill.job_id == job_id).all()
    
    result = []
    for js in job_skills:
        skill = db.query(Skill).filter(Skill.id == js.skill_id).first()
        result.append({
            "id": js.id,
            "skill_id": js.skill_id,
            "skill_name": skill.name,
            "skill_category": skill.category,
            "proficiency_level": js.proficiency_level,
            "is_required": js.is_required,
            "years_required": js.years_required
        })
    
    return {"skills": result, "total": len(result)}


@router.delete("/{job_id}/skills/{job_skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_skill_from_job(
    job_id: int,
    job_skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remover una skill de una vacante"""
    job_skill = db.query(JobSkill).filter(
        JobSkill.id == job_skill_id,
        JobSkill.job_id == job_id
    ).first()
    
    if not job_skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job skill not found"
        )
    
    db.delete(job_skill)
    db.commit()
    
    return None