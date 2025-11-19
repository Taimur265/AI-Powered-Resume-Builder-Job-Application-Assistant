from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Resume, ResumeVersion
from ..schemas.resume import (
    ResumeCreate, ResumeResponse, ResumeOptimize, ResumeOptimizeResponse,
    ResumeTailor, ResumeTailorResponse
)
from ..services.resume_service import resume_service
from .auth import get_current_user

router = APIRouter(prefix="/resume", tags=["Resume"])


@router.post("/create", response_model=ResumeResponse)
async def create_resume(
    resume_data: ResumeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new resume"""
    db_resume = Resume(
        user_id=current_user.id,
        name=resume_data.name,
        is_master=resume_data.is_master,
        template=resume_data.template,
        personal_info=resume_data.personal_info.model_dump(),
        target_job_title=resume_data.target_job_title,
        experience_level=resume_data.experience_level,
        industry=resume_data.industry,
        career_situation=resume_data.career_situation,
        professional_summary=resume_data.professional_summary,
        work_experience=[exp.model_dump() for exp in resume_data.work_experience],
        education=[edu.model_dump() for edu in resume_data.education],
        skills=resume_data.skills.model_dump() if resume_data.skills else None,
        projects=[proj.model_dump() for proj in resume_data.projects],
        additional_sections=resume_data.additional_sections.model_dump() if resume_data.additional_sections else None
    )

    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    # Update user stats
    current_user.resumes_created += 1
    db.commit()

    return db_resume


@router.get("/list", response_model=List[ResumeResponse])
async def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all resumes for current user"""
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return resumes


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific resume"""
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    return resume


@router.post("/optimize", response_model=ResumeOptimizeResponse)
async def optimize_resume(
    optimize_request: ResumeOptimize,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Optimize a resume with AI enhancement"""
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == optimize_request.resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Prepare resume data for optimization
    resume_data = {
        "personal_info": resume.personal_info,
        "professional_summary": resume.professional_summary,
        "work_experience": resume.work_experience,
        "education": resume.education,
        "skills": resume.skills,
        "projects": resume.projects
    }

    # Call AI service
    result = await resume_service.optimize_resume(
        resume_data,
        optimize_request.target_job_title or resume.target_job_title,
        optimize_request.industry or resume.industry
    )

    # Update resume with optimized content
    if "enhanced_summary" in result:
        resume.professional_summary = result["enhanced_summary"]

    if "ats_score" in result:
        resume.ats_score = result.get("ats_score")
        resume.keywords_present = result.get("keywords_added", [])
        resume.keywords_missing = result.get("keywords_missing", [])
        resume.improvements_made = result.get("improvements_made", [])

    db.commit()

    return ResumeOptimizeResponse(
        resume_id=resume.id,
        ats_score=result.get("ats_score", 0),
        improvements_made=result.get("improvements_made", []),
        keywords_present=result.get("keywords_added", []),
        keywords_missing=result.get("keywords_missing", []),
        keywords_optional=result.get("keywords_optional", []),
        enhanced_summary=result.get("enhanced_summary", ""),
        enhanced_experience=result.get("enhanced_experience", []),
        original_summary=resume_data.get("professional_summary"),
        original_experience=resume_data.get("work_experience")
    )


@router.post("/tailor", response_model=ResumeTailorResponse)
async def tailor_resume(
    tailor_request: ResumeTailor,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Tailor a resume to a specific job description"""
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == tailor_request.resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Prepare resume data
    resume_data = {
        "personal_info": resume.personal_info,
        "professional_summary": resume.professional_summary,
        "work_experience": resume.work_experience,
        "education": resume.education,
        "skills": resume.skills,
        "projects": resume.projects
    }

    # Call AI service
    result = await resume_service.tailor_resume(
        resume_data,
        tailor_request.job_description,
        tailor_request.company_name,
        tailor_request.customization_level
    )

    # Create a new version
    version = ResumeVersion(
        resume_id=resume.id,
        version_name=f"Tailored for {tailor_request.company_name or 'Job'}",
        tailored_for_company=tailor_request.company_name,
        match_score=result.get("new_match_score", 0),
        changes_made=result.get("changes", {}),
        content_snapshot={
            "summary": result.get("tailored_summary"),
            "experience": result.get("tailored_experience"),
            "skills": result.get("tailored_skills")
        }
    )

    db.add(version)

    # Update user stats
    current_user.jobs_tailored += 1
    db.commit()
    db.refresh(version)

    # Build response
    return ResumeTailorResponse(
        original_match_score=result.get("original_match_score", 0),
        new_match_score=result.get("new_match_score", 0),
        keyword_analysis=result.get("keyword_analysis", []),
        requirement_matches=result.get("requirement_matches", []),
        changes_made=result.get("changes", {}),
        tailored_resume=resume,
        version_id=version.id
    )


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a resume"""
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    db.delete(resume)
    db.commit()

    return {"message": "Resume deleted successfully"}
