from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models.cv import CV
from app.models.candidate import Candidate
from app.models.user import User
from app.schemas.cv import CVUploadResponse, CVResponse
from app.dependencies import get_current_user
from app.services.document_intelligence import document_intelligence_service
import uuid

router = APIRouter(prefix="/cvs", tags=["CVs"])


@router.post("/upload/{candidate_id}", response_model=CVUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_cv(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Subir un CV para un candidato"""
    
    # Verificar que el candidato existe
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Validar tipo de archivo
    allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are allowed"
        )
    
    # Leer contenido del archivo
    file_content = await file.read()
    file_size = len(file_content)
    
    # Generar nombre único para el archivo
    file_extension = ".pdf" if file.content_type == "application/pdf" else ".docx"
    unique_filename = f"{candidate_id}_{uuid.uuid4()}{file_extension}"
    
    try:
        # Subir a Azure Blob Storage
        blob_url = document_intelligence_service.upload_to_blob(file_content, unique_filename)
        
        # Crear registro en la base de datos
        db_cv = CV(
            candidate_id=candidate_id,
            filename=file.filename,
            blob_url=blob_url,
            file_type=file.content_type,
            file_size=file_size,
            is_processed="PENDING"
        )
        
        db.add(db_cv)
        db.commit()
        db.refresh(db_cv)
        
        # Procesar el CV en segundo plano (de forma síncrona por ahora)
        try:
            parsed_data = document_intelligence_service.analyze_cv(file_content)
            
            # Actualizar el registro con los datos parseados
            db_cv.extracted_text = parsed_data["extracted_text"]
            db_cv.parsed_data = parsed_data
            db_cv.is_processed = "COMPLETED"
            db_cv.processed_at = datetime.utcnow()
            
            db.commit()
            db.refresh(db_cv)
            
        except Exception as e:
            # Si falla el procesamiento, marcar como fallido pero no eliminar el CV
            db_cv.is_processed = "FAILED"
            db_cv.processing_error = str(e)
            db.commit()
        
        return db_cv
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading CV: {str(e)}"
        )


@router.get("/{cv_id}", response_model=CVResponse)
def get_cv(
    cv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener un CV por ID"""
    cv = db.query(CV).filter(CV.id == cv_id).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found"
        )
    
    return cv


@router.get("/candidate/{candidate_id}", response_model=list[CVResponse])
def get_candidate_cvs(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtener todos los CVs de un candidato"""
    cvs = db.query(CV).filter(CV.candidate_id == candidate_id).all()
    return cvs


@router.delete("/{cv_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cv(
    cv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Eliminar un CV"""
    cv = db.query(CV).filter(CV.id == cv_id).first()
    
    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found"
        )
    
    # TODO: También eliminar el archivo de Azure Blob Storage
    
    db.delete(cv)
    db.commit()
    
    return None
