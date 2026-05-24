"""
Script para crear todas las tablas en la base de datos
"""
from app.database import engine, Base
from app.models import (
    User, Candidate, CV, Skill, Job, 
    JobRequirement, JobSkill, CandidateSkill, Application
)


def create_tables():
    print("Creando tablas en la base de datos...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas exitosamente!")


if __name__ == "__main__":
    create_tables()
