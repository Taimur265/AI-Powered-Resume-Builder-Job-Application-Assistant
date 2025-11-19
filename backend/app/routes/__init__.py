from .auth import router as auth_router
from .resume import router as resume_router
from .cover_letter import router as cover_letter_router
from .interview import router as interview_router
from .job import router as job_router

__all__ = [
    "auth_router",
    "resume_router",
    "cover_letter_router",
    "interview_router",
    "job_router"
]
