from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class SpecialCircumstances(BaseModel):
    career_change: Optional[str] = None
    employment_gap: Optional[str] = None
    relocation: Optional[str] = None
    salary_expectations: Optional[str] = None
    referral: Optional[str] = None


class CoverLetterCreate(BaseModel):
    job_description: str
    resume_id: int
    company_name: str
    job_title: str
    hiring_manager_name: Optional[str] = None

    why_company: Optional[str] = None
    why_role: Optional[str] = None
    key_achievement: Optional[str] = None

    tone: str = "professional"  # professional, confident, enthusiastic, conversational
    length: str = "standard"  # short, standard, detailed

    special_circumstances: Optional[SpecialCircumstances] = None


class CoverLetterResponse(BaseModel):
    id: int
    company_name: str
    job_title: str
    tone: str
    length: str

    content: str
    word_count: int
    personalization_score: int

    alternative_openings: List[str]
    achievements_highlighted: List[str]
    company_research_used: List[str]

    created_at: datetime

    class Config:
        from_attributes = True


class CoverLetterRegenerate(BaseModel):
    cover_letter_id: int
    new_tone: Optional[str] = None
    make_concise: bool = False
    add_achievement: Optional[str] = None
    adjust_company_research: Optional[str] = None
