from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class InterviewPrepCreate(BaseModel):
    job_description: str
    resume_id: int

    interview_type: str  # phone, technical, behavioral, case-study, panel, final
    company_name: Optional[str] = None
    interviewer_role: Optional[str] = None  # HR, hiring-manager, technical-lead, executive

    known_questions: Optional[List[str]] = []
    weak_areas: Optional[List[str]] = []
    industry: Optional[str] = None


class InterviewQuestionResponse(BaseModel):
    id: int
    question: str
    category: str
    likelihood: int

    suggested_answer: str
    answer_structure: Optional[Dict[str, str]]  # STAR format
    why_it_works: List[str]

    follow_up_questions: List[str]
    practice_tips: List[str]

    is_gap_alert: bool
    bridging_strategy: Optional[str]

    user_answer: Optional[str]
    times_practiced: int
    user_confidence: Optional[int]

    class Config:
        from_attributes = True


class InterviewPrepResponse(BaseModel):
    id: int
    interview_type: str
    company_name: Optional[str]
    job_title: Optional[str]
    estimated_duration: str

    questions: List[InterviewQuestionResponse]
    questions_to_ask: List[Dict[str, str]]  # [{question, why_good}]

    key_numbers: List[str]
    key_achievements: List[str]
    company_research: List[str]

    created_at: datetime

    class Config:
        from_attributes = True


class PracticeAnswer(BaseModel):
    question_id: int
    user_answer: str


class PracticeAnswerFeedback(BaseModel):
    relevance_score: int  # 1-10
    specificity_score: int  # 1-10
    quantification_score: int  # 1-10
    structure_score: int  # 1-10
    length_score: int  # 1-10

    overall_score: int
    feedback: str
    suggestions: List[str]
