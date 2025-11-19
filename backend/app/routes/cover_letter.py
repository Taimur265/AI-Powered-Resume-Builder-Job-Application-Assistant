from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Resume, CoverLetter
from ..schemas.cover_letter import CoverLetterCreate, CoverLetterResponse
from ..services.cover_letter_service import cover_letter_service
from .auth import get_current_user

router = APIRouter(prefix="/cover-letter", tags=["Cover Letter"])


@router.post("/generate", response_model=CoverLetterResponse)
async def generate_cover_letter(
    letter_request: CoverLetterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a personalized cover letter"""
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == letter_request.resume_id,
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
        "skills": resume.skills
    }

    # Call AI service
    result = await cover_letter_service.generate_cover_letter(
        resume_data=resume_data,
        job_description=letter_request.job_description,
        company_name=letter_request.company_name,
        job_title=letter_request.job_title,
        tone=letter_request.tone,
        length=letter_request.length,
        why_company=letter_request.why_company,
        why_role=letter_request.why_role,
        key_achievement=letter_request.key_achievement,
        hiring_manager=letter_request.hiring_manager_name,
        special_circumstances=letter_request.special_circumstances.model_dump() if letter_request.special_circumstances else None
    )

    # Save cover letter
    db_letter = CoverLetter(
        user_id=current_user.id,
        company_name=letter_request.company_name,
        job_title=letter_request.job_title,
        hiring_manager_name=letter_request.hiring_manager_name,
        tone=letter_request.tone,
        length=letter_request.length,
        content=result.get("content", ""),
        why_company=letter_request.why_company,
        why_role=letter_request.why_role,
        key_achievement=letter_request.key_achievement,
        special_circumstances=letter_request.special_circumstances.model_dump() if letter_request.special_circumstances else None,
        personalization_score=result.get("personalization_score", 0),
        alternative_openings=result.get("alternative_openings", []),
        company_research_used=result.get("company_research_used", []),
        achievements_highlighted=result.get("achievements_highlighted", [])
    )

    db.add(db_letter)

    # Update user stats
    current_user.cover_letters_generated += 1
    db.commit()
    db.refresh(db_letter)

    return CoverLetterResponse(
        id=db_letter.id,
        company_name=db_letter.company_name,
        job_title=db_letter.job_title,
        tone=db_letter.tone,
        length=db_letter.length,
        content=db_letter.content,
        word_count=result.get("word_count", len(db_letter.content.split())),
        personalization_score=db_letter.personalization_score,
        alternative_openings=db_letter.alternative_openings,
        achievements_highlighted=db_letter.achievements_highlighted,
        company_research_used=db_letter.company_research_used,
        created_at=db_letter.created_at
    )


@router.get("/list", response_model=List[CoverLetterResponse])
async def list_cover_letters(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all cover letters for current user"""
    letters = db.query(CoverLetter).filter(CoverLetter.user_id == current_user.id).all()

    return [
        CoverLetterResponse(
            id=letter.id,
            company_name=letter.company_name,
            job_title=letter.job_title,
            tone=letter.tone,
            length=letter.length,
            content=letter.content,
            word_count=len(letter.content.split()),
            personalization_score=letter.personalization_score or 0,
            alternative_openings=letter.alternative_openings or [],
            achievements_highlighted=letter.achievements_highlighted or [],
            company_research_used=letter.company_research_used or [],
            created_at=letter.created_at
        )
        for letter in letters
    ]


@router.get("/{letter_id}", response_model=CoverLetterResponse)
async def get_cover_letter(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific cover letter"""
    letter = db.query(CoverLetter).filter(
        CoverLetter.id == letter_id,
        CoverLetter.user_id == current_user.id
    ).first()

    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter not found"
        )

    return CoverLetterResponse(
        id=letter.id,
        company_name=letter.company_name,
        job_title=letter.job_title,
        tone=letter.tone,
        length=letter.length,
        content=letter.content,
        word_count=len(letter.content.split()),
        personalization_score=letter.personalization_score or 0,
        alternative_openings=letter.alternative_openings or [],
        achievements_highlighted=letter.achievements_highlighted or [],
        company_research_used=letter.company_research_used or [],
        created_at=letter.created_at
    )


@router.post("/{letter_id}/regenerate")
async def regenerate_cover_letter(
    letter_id: int,
    new_tone: str = None,
    make_concise: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Regenerate or modify a cover letter"""
    letter = db.query(CoverLetter).filter(
        CoverLetter.id == letter_id,
        CoverLetter.user_id == current_user.id
    ).first()

    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter not found"
        )

    if new_tone:
        result = await cover_letter_service.adjust_tone(letter.content, new_tone)
        letter.content = result.get("content", letter.content)
        letter.tone = new_tone

    if make_concise:
        result = await cover_letter_service.make_concise(letter.content)
        letter.content = result.get("content", letter.content)

    db.commit()
    db.refresh(letter)

    return CoverLetterResponse(
        id=letter.id,
        company_name=letter.company_name,
        job_title=letter.job_title,
        tone=letter.tone,
        length=letter.length,
        content=letter.content,
        word_count=len(letter.content.split()),
        personalization_score=letter.personalization_score or 0,
        alternative_openings=letter.alternative_openings or [],
        achievements_highlighted=letter.achievements_highlighted or [],
        company_research_used=letter.company_research_used or [],
        created_at=letter.created_at
    )


@router.delete("/{letter_id}")
async def delete_cover_letter(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a cover letter"""
    letter = db.query(CoverLetter).filter(
        CoverLetter.id == letter_id,
        CoverLetter.user_id == current_user.id
    ).first()

    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter not found"
        )

    db.delete(letter)
    db.commit()

    return {"message": "Cover letter deleted successfully"}
