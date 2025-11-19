from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PersonalInfo(BaseModel):
    full_name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    professional_title: Optional[str] = None


class WorkExperience(BaseModel):
    company: str
    title: str
    location: Optional[str] = None
    start_date: str
    end_date: Optional[str] = None  # None for current
    responsibilities: str
    achievements: Optional[str] = None
    tools_technologies: Optional[List[str]] = []


class Education(BaseModel):
    degree: str
    institution: str
    year: str
    gpa: Optional[str] = None
    coursework: Optional[List[str]] = []
    achievements: Optional[List[str]] = []


class Skills(BaseModel):
    technical: List[str] = []
    soft: List[str] = []
    languages: List[str] = []
    certifications: List[str] = []


class Project(BaseModel):
    name: str
    description: str
    technologies: List[str] = []
    link: Optional[str] = None


class AdditionalSections(BaseModel):
    publications: List[str] = []
    volunteer: List[str] = []
    awards: List[str] = []
    interests: List[str] = []


class ResumeCreate(BaseModel):
    name: str = "My Resume"
    is_master: bool = False
    template: str = "professional-classic"

    personal_info: PersonalInfo
    target_job_title: Optional[str] = None
    experience_level: Optional[str] = None
    industry: Optional[str] = None
    career_situation: Optional[str] = None

    professional_summary: Optional[str] = None
    work_experience: List[WorkExperience] = []
    education: List[Education] = []
    skills: Optional[Skills] = None
    projects: List[Project] = []
    additional_sections: Optional[AdditionalSections] = None


class ResumeResponse(BaseModel):
    id: int
    name: str
    is_master: bool
    template: str

    personal_info: Optional[Dict[str, Any]]
    target_job_title: Optional[str]
    experience_level: Optional[str]
    industry: Optional[str]
    career_situation: Optional[str]

    professional_summary: Optional[str]
    work_experience: Optional[List[Dict[str, Any]]]
    education: Optional[List[Dict[str, Any]]]
    skills: Optional[Dict[str, Any]]
    projects: Optional[List[Dict[str, Any]]]
    additional_sections: Optional[Dict[str, Any]]

    ats_score: Optional[int]
    keywords_present: Optional[List[str]]
    keywords_missing: Optional[List[str]]
    improvements_made: Optional[List[str]]

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ResumeOptimize(BaseModel):
    resume_id: int
    target_job_title: Optional[str] = None
    industry: Optional[str] = None


class ResumeOptimizeResponse(BaseModel):
    resume_id: int
    ats_score: int
    improvements_made: List[str]
    keywords_present: List[str]
    keywords_missing: List[str]
    keywords_optional: List[str]

    enhanced_summary: str
    enhanced_experience: List[Dict[str, Any]]

    original_summary: Optional[str]
    original_experience: Optional[List[Dict[str, Any]]]


class ResumeTailor(BaseModel):
    resume_id: int
    job_description: str
    company_name: Optional[str] = None
    priority_keywords: Optional[List[str]] = []
    customization_level: str = "medium"  # light, medium, heavy


class KeywordAnalysis(BaseModel):
    keyword: str
    in_jd_count: int
    in_resume: bool


class RequirementMatch(BaseModel):
    requirement: str
    matched: bool
    notes: Optional[str] = None


class ResumeTailorResponse(BaseModel):
    original_match_score: int
    new_match_score: int

    keyword_analysis: List[KeywordAnalysis]
    requirement_matches: List[RequirementMatch]

    changes_made: Dict[str, Any]  # {summary: {before, after}, experience: [{before, after}], skills_reordered: []}

    tailored_resume: ResumeResponse
    version_id: int
