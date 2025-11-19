from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class JobAnalyze(BaseModel):
    job_description: str
    job_url: Optional[str] = None


class KeywordExtraction(BaseModel):
    must_have: List[Dict[str, int]]  # [{keyword: count}]
    important: List[str]
    optional: List[str]


class JobAnalyzeResponse(BaseModel):
    title: str
    company: str
    location: Optional[str]

    keywords: KeywordExtraction
    requirements: List[str]
    responsibilities: List[str]
    qualifications: List[str]
    soft_skills: List[str]

    job_id: int


class JobApplicationCreate(BaseModel):
    company_name: str
    job_title: str
    location: Optional[str] = None
    salary_range: Optional[str] = None
    job_url: Optional[str] = None

    job_id: Optional[int] = None
    resume_version_id: Optional[int] = None

    applied_date: Optional[date] = None
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    notes: Optional[str] = None


class JobApplicationUpdate(BaseModel):
    status: Optional[str] = None
    response_date: Optional[date] = None
    follow_up_date: Optional[date] = None
    notes: Optional[str] = None
    interview_dates: Optional[List[Dict[str, Any]]] = None
    outcome_notes: Optional[str] = None
    rejection_reason: Optional[str] = None
    offer_details: Optional[Dict[str, Any]] = None


class JobApplicationResponse(BaseModel):
    id: int
    company_name: str
    job_title: str
    location: Optional[str]
    salary_range: Optional[str]
    job_url: Optional[str]

    status: str
    applied_date: Optional[date]
    response_date: Optional[date]
    follow_up_date: Optional[date]

    contact_person: Optional[str]
    notes: Optional[str]

    match_score: Optional[int]

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ApplicationAnalytics(BaseModel):
    total_applications: int
    response_rate: float
    interview_rate: float
    offer_rate: float
    avg_response_days: Optional[float]

    by_status: Dict[str, int]
    by_month: List[Dict[str, Any]]
    top_performing_resumes: List[Dict[str, Any]]
