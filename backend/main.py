from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import engine, Base
from app.routes import auth_router, resume_router, cover_letter_router, interview_router, job_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create database tables
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown


app = FastAPI(
    title="AI Resume Builder & Job Application Assistant",
    description="AI-powered platform for resume optimization, cover letter generation, and interview preparation",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(cover_letter_router)
app.include_router(interview_router)
app.include_router(job_router)


@app.get("/")
async def root():
    return {
        "message": "AI Resume Builder & Job Application Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "features": [
            "Smart Resume Builder with ATS optimization",
            "Job Description Analyzer & Resume Tailor",
            "AI Cover Letter Generator",
            "Interview Preparation Assistant",
            "Application Tracker & Analytics"
        ]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
