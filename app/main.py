from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, candidates, jobs, skills, applications, cvs, public

app = FastAPI(
    title="Recruitment Ecosystem API",
    description="Backend para el ecosistema de reclutamiento - Módulo 3 Diplomado BuddhaCode",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En desarrollo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(public.router)  # Público primero (sin auth)
app.include_router(auth.router)
app.include_router(candidates.router)
app.include_router(jobs.router)
app.include_router(skills.router)
app.include_router(applications.router)
app.include_router(cvs.router)


@app.get("/")
async def root():
    return {
        "message": "Recruitment Ecosystem API",
        "version": "1.0.0",
        "status": "active"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
