from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class InterviewPrep(Base):
    __tablename__ = "interview_preps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_application_id = Column(Integer, ForeignKey("job_applications.id"))

    # Interview context
    interview_type = Column(String(100))  # phone, technical, behavioral, case-study, panel, final
    company_name = Column(String(255))
    job_title = Column(String(255))
    interviewer_role = Column(String(100))  # HR, hiring-manager, technical-lead, executive

    # User inputs
    known_questions = Column(JSON)  # Questions they've been told to prepare
    weak_areas = Column(JSON)  # Topics they're nervous about

    # Generated content
    key_numbers = Column(JSON)  # Numbers to memorize
    key_achievements = Column(JSON)  # Achievements to reference
    company_research = Column(JSON)  # Company notes
    questions_to_ask = Column(JSON)  # Questions for interviewer

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="interview_preps")
    job_application = relationship("JobApplication", back_populates="interview_prep")
    questions = relationship("InterviewQuestion", back_populates="interview_prep", cascade="all, delete-orphan")


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, index=True)
    interview_prep_id = Column(Integer, ForeignKey("interview_preps.id"), nullable=False)

    # Question details
    question = Column(Text, nullable=False)
    category = Column(String(100))  # opener, behavioral, technical, company-specific
    likelihood = Column(Integer)  # Percentage likelihood of being asked

    # Suggested answer
    suggested_answer = Column(Text)
    answer_structure = Column(JSON)  # For STAR format: {situation, task, action, result}
    why_it_works = Column(JSON)  # Explanation of why the answer is effective

    # Follow-up preparation
    follow_up_questions = Column(JSON)
    practice_tips = Column(JSON)

    # Gap alert (if question addresses a weakness)
    is_gap_alert = Column(Boolean, default=False)
    bridging_strategy = Column(Text)

    # User's custom answer
    user_answer = Column(Text)

    # Practice tracking
    times_practiced = Column(Integer, default=0)
    last_practiced = Column(DateTime)
    user_confidence = Column(Integer)  # 1-10 rating

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    interview_prep = relationship("InterviewPrep", back_populates="questions")
