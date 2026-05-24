from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.job import Job
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.cv import CV
from app.models.job_skill import JobSkill
from app.models.skill import Skill
from app.models.candidate_skill import CandidateSkill
from app.services.claude_analyzer import claude_analyzer
from app.services.document_intelligence import document_intelligence_service
from app.config import settings
from pydantic import BaseModel
from typing import Optional
from azure.storage.blob import BlobServiceClient
import uuid
from datetime import datetime
import io
from docx import Document as DocxDocument

router = APIRouter(prefix="/public", tags=["Public"])


class JobWithSkills(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str]
    job_type: Optional[str]
    seniority_level: Optional[str]
    description: str
    salary_min: Optional[int]
    salary_max: Optional[int]
    salary_currency: Optional[str]
    is_remote: Optional[bool]
    skills: list


@router.get("/jobs")
def get_public_jobs(db: Session = Depends(get_db)):
    """Obtener vacantes abiertas para el portal público"""
    jobs = db.query(Job).filter(Job.status == "OPEN").order_by(Job.created_at.desc()).all()
    
    result = []
    for job in jobs:
        # Obtener skills requeridas
        job_skills = db.query(JobSkill).filter(JobSkill.job_id == job.id).all()
        
        skills_list = []
        for js in job_skills:
            skill = db.query(Skill).filter(Skill.id == js.skill_id).first()
            if skill:
                skills_list.append({
                    "skill_name": skill.name,
                    "skill_category": skill.category,
                    "proficiency_level": js.proficiency_level,
                    "is_required": js.is_required,
                    "years_required": js.years_required
                })
        
        result.append({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "job_type": job.job_type,
            "seniority_level": job.seniority_level,
            "description": job.description,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "salary_currency": job.salary_currency,
            "is_remote": job.is_remote,
            "skills": skills_list
        })
    
    return {"jobs": result, "total": len(result)}


@router.post("/apply", status_code=status.HTTP_201_CREATED)
async def apply_to_job(
    job_id: int = Form(...),
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    cv_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Endpoint público para aplicar a una vacante con análisis automático de Claude
    """
    
    # 1. Verificar que la vacante existe y está abierta
    job = db.query(Job).filter(Job.id == job_id, Job.status == "OPEN").first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or not open"
        )
    
    # 2. Buscar candidato existente o crear nuevo
    existing_candidate = db.query(Candidate).filter(Candidate.email == email).first()
    
    if existing_candidate:
        # Verificar aplicación duplicada
        existing_application = db.query(Application).filter(
            Application.candidate_id == existing_candidate.id,
            Application.job_id == job_id
        ).first()
        
        if existing_application:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya has aplicado a esta vacante anteriormente"
            )
        
        candidate = existing_candidate
    else:
        # Crear nuevo candidato
        candidate = Candidate(
            full_name=full_name,
            email=email,
            phone=phone,
            status="NEW"
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
    
    # 3. Subir CV a Azure Blob Storage
    try:
        blob_service_client = BlobServiceClient.from_connection_string(
            settings.azure_storage_connection_string
        )
        container_client = blob_service_client.get_container_client(
            settings.azure_storage_container_name
        )
        
        file_extension = cv_file.filename.split('.')[-1]
        blob_name = f"{candidate.id}_{uuid.uuid4()}.{file_extension}"
        
        file_content = await cv_file.read()
        
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(file_content, overwrite=True)
        blob_url = blob_client.url
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading CV: {str(e)}"
        )
    
    # 4. Extraer texto del CV
    extracted_text = ""
    parsed_data = {}
    
    if cv_file.content_type == "application/pdf":
        # PDFs con Azure Document Intelligence
        try:
            parsed_result = document_intelligence_service.analyze_cv(file_content)
            extracted_text = parsed_result.get('extracted_text', '')
            parsed_data = parsed_result
        except Exception as e:
            print(f"Error extracting PDF: {str(e)}")
    
    elif "word" in cv_file.content_type or cv_file.filename.endswith('.docx'):
        # DOCX con python-docx
        try:
            doc = DocxDocument(io.BytesIO(file_content))
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            extracted_text = "\n".join(paragraphs)
            parsed_data = {"extracted_text": extracted_text, "page_count": len(doc.sections)}
        except Exception as e:
            print(f"Error extracting DOCX: {str(e)}")
    
    # 5. Guardar CV en BD
    cv_record = CV(
        candidate_id=candidate.id,
        filename=cv_file.filename,
        blob_url=blob_url,
        file_type=cv_file.content_type[:200] if cv_file.content_type else "unknown",  # Truncar a 200 chars
        file_size=len(file_content),
        extracted_text=extracted_text,
        parsed_data=str(parsed_data) if parsed_data else None,
        is_processed="COMPLETED"
    )
    db.add(cv_record)
    db.commit()
    db.refresh(cv_record)
    
    # 6. Analizar CV con Claude API
    try:
        # Extraer datos estructurados del CV
        cv_data = claude_analyzer.extract_cv_data(extracted_text)
        
        # Obtener requisitos de la vacante
        job_skills = db.query(JobSkill).filter(JobSkill.job_id == job_id).all()
        job_requirements = []
        for js in job_skills:
            skill = db.query(Skill).filter(Skill.id == js.skill_id).first()
            if skill:
                job_requirements.append({
                    "skill_name": skill.name,
                    "proficiency_level": js.proficiency_level,
                    "years_required": js.years_required,
                    "is_required": js.is_required
                })
        
        # Calcular match score
        match_result = claude_analyzer.calculate_match_score(
            cv_text=extracted_text,
            extracted_data=cv_data,
            job_requirements=job_requirements
        )
        
        # 7. Guardar skills del candidato en la BD
        for skill_data in cv_data.get('skills', []):
            # Buscar o crear la skill en el catálogo
            skill = db.query(Skill).filter(Skill.name.ilike(skill_data['name'])).first()
            if not skill:
                skill = Skill(
                    name=skill_data['name'],
                    category="TECHNICAL"
                )
                db.add(skill)
                db.commit()
                db.refresh(skill)
            
            # Crear candidate_skill
            candidate_skill = CandidateSkill(
                candidate_id=candidate.id,
                skill_id=skill.id,
                proficiency_level=skill_data.get('proficiency', 'INTERMEDIATE'),
                years_experience=skill_data.get('years', 0),
                source="CV_EXTRACTED"
            )
            db.add(candidate_skill)
        
        db.commit()
        
    except Exception as e:
        print(f"Error analyzing with Claude: {str(e)}")
        match_result = {
            "match_score": 0,
            "recommendation": "ERROR",
            "analysis": f"Error en análisis: {str(e)}"
        }
    
    # 8. Crear aplicación con score
    application = Application(
        candidate_id=candidate.id,
        job_id=job_id,
        status="APPLIED",
        source="PUBLIC_PORTAL",
        match_score=match_result.get('match_score', 0),
        ai_summary=match_result.get('analysis', '')
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    
    return {
        "message": "Application submitted successfully",
        "candidate_id": candidate.id,
        "application_id": application.id,
        "match_score": match_result.get('match_score', 0),
        "recommendation": match_result.get('recommendation', 'PENDING'),
        "status": "APPLIED"
    }
