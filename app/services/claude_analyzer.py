"""
Servicio de análisis de CVs con Claude API
Extrae información estructurada del CV y calcula match score con requisitos de la vacante
"""

import json
from typing import Dict, List, Optional
from anthropic import Anthropic
from app.config import settings


class ClaudeAnalyzer:
    def __init__(self):
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = "claude-sonnet-4-20250514"
    
    def extract_cv_data(self, cv_text: str) -> Dict:
        """
        Extrae información estructurada del CV usando Claude API
        
        Returns:
            {
                "skills": [
                    {"name": "Python", "years": 8, "proficiency": "EXPERT"},
                    {"name": "C#", "years": 6, "proficiency": "ADVANCED"}
                ],
                "education": [
                    {"degree": "Ingeniería en Informática", "institution": "UCV", "year": 2016}
                ],
                "certifications": [...],
                "languages": [...],
                "total_experience_years": 8
            }
        """
        
        prompt = f"""Analiza este CV y extrae la información en formato JSON estructurado.

CV:
{cv_text}

Debes extraer:
1. **skills**: Lista de habilidades técnicas con años de experiencia estimados y nivel de proficiencia
2. **education**: Educación (título, institución, año)
3. **certifications**: Certificaciones si las menciona
4. **languages**: Idiomas con nivel
5. **total_experience_years**: Años totales de experiencia profesional

Para cada skill técnica, estima los años de experiencia basándote en:
- Cuándo la mencionan en su experiencia laboral
- El contexto de uso (si dice "experto en X" o "conocimientos básicos")
- Los años trabajados en empresas donde usaron esa tecnología

Nivel de proficiencia:
- BASIC: 0-1 años o menciona "conocimientos básicos"
- INTERMEDIATE: 2-3 años
- ADVANCED: 4-6 años  
- EXPERT: 7+ años o menciona "experto/senior"

Responde SOLO con JSON válido, sin explicaciones adicionales:

{{
  "skills": [
    {{"name": "Python", "years": 8, "proficiency": "EXPERT"}},
    {{"name": "C#", "years": 6, "proficiency": "ADVANCED"}}
  ],
  "education": [
    {{"degree": "Ingeniería en Informática", "institution": "UCV", "year": 2016}}
  ],
  "certifications": [],
  "languages": [
    {{"name": "Español", "level": "Nativo"}},
    {{"name": "Inglés", "level": "Avanzado"}}
  ],
  "total_experience_years": 8
}}"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extraer el JSON de la respuesta
            response_text = response.content[0].text.strip()
            
            # Limpiar markdown si existe
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            extracted_data = json.loads(response_text)
            return extracted_data
            
        except Exception as e:
            print(f"Error extracting CV data: {str(e)}")
            # Retornar estructura vacía en caso de error
            return {
                "skills": [],
                "education": [],
                "certifications": [],
                "languages": [],
                "total_experience_years": 0
            }
    
    def calculate_match_score(
        self, 
        cv_text: str,
        extracted_data: Dict,
        job_requirements: List[Dict]
    ) -> Dict:
        """
        Calcula el match score entre el CV y los requisitos de la vacante
        
        Args:
            cv_text: Texto completo del CV
            extracted_data: Datos extraídos del CV
            job_requirements: Lista de skills requeridas por la vacante
                [
                    {"skill_name": "Python", "proficiency_level": "ADVANCED", 
                     "years_required": 5, "is_required": True}
                ]
        
        Returns:
            {
                "match_score": 85,
                "recommendation": "STRONG_MATCH",
                "strengths": ["Tiene Python 8 años (requiere 5)"],
                "gaps": ["No tiene Docker"],
                "analysis": "Resumen detallado del análisis"
            }
        """
        
        # Preparar contexto de requisitos
        requirements_text = "\n".join([
            f"- {req['skill_name']}: Nivel {req['proficiency_level']}, "
            f"{req['years_required']} años, "
            f"{'OBLIGATORIO' if req['is_required'] else 'Deseable'}"
            for req in job_requirements
        ])
        
        # Preparar skills del candidato
        candidate_skills_text = "\n".join([
            f"- {skill['name']}: {skill['years']} años, Nivel {skill['proficiency']}"
            for skill in extracted_data.get('skills', [])
        ])
        
        prompt = f"""Eres un experto reclutador de tecnología. Analiza si este candidato es adecuado para esta vacante.

REQUISITOS DE LA VACANTE:
{requirements_text}

SKILLS DEL CANDIDATO:
{candidate_skills_text}

CV COMPLETO:
{cv_text}

Analiza y responde SOLO con JSON válido:

{{
  "match_score": 85,
  "recommendation": "STRONG_MATCH",
  "strengths": [
    "Tiene Python con 8 años de experiencia, superando los 5 años requeridos",
    "Tiene C# nivel avanzado con 6 años, cumpliendo requisito"
  ],
  "gaps": [
    "No menciona Docker que era deseable"
  ],
  "analysis": "Candidato senior muy calificado que cumple todos los requisitos obligatorios..."
}}

Criterios para match_score (0-100):
- 90-100: Cumple TODO + experiencia superior
- 75-89: Cumple todos los obligatorios
- 50-74: Cumple algunos obligatorios
- 0-49: No cumple requisitos clave

Criterios para recommendation:
- STRONG_MATCH: 75+, cumple obligatorios
- PARTIAL_MATCH: 50-74, cumple algunos
- NO_MATCH: <50, no cumple básicos"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = response.content[0].text.strip()
            
            # Limpiar markdown
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            
            match_result = json.loads(response_text)
            return match_result
            
        except Exception as e:
            print(f"Error calculating match score: {str(e)}")
            return {
                "match_score": 0,
                "recommendation": "ERROR",
                "strengths": [],
                "gaps": [],
                "analysis": f"Error al analizar: {str(e)}"
            }


# Instancia global
claude_analyzer = ClaudeAnalyzer()