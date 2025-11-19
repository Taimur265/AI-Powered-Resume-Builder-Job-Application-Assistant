from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class Job(Base):
    """Stores job description information for analysis"""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    # Job details
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    job_type = Column(String(50))  # full-time, part-time, contract
    experience_level = Column(String(50))
    salary_range = Column(String(100))

    # Job description
    description = Column(Text, nullable=False)
    requirements = Column(JSON)  # Parsed requirements list
    responsibilities = Column(JSON)  # Parsed responsibilities list

    # Analysis results
    keywords_extracted = Column(JSON)  # {must_have: [], important: [], optional: []}
    skills_required = Column(JSON)
    qualifications = Column(JSON)

    source_url = Column(String(500))

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    applications = relationship("JobApplication", back_populates="job")


class JobApplication(Base):
    """Tracks user's job applications"""
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"))

    # Application details
    company_name = Column(String(255), nullable=False)
    job_title = Column(String(255), nullable=False)
    location = Column(String(255))
    salary_range = Column(String(100))
    job_url = Column(String(500))

    # Status tracking
    status = Column(String(50), default="applied")  # applied, screening, interview, offer, accepted, rejected
    applied_date = Column(Date)
    response_date = Column(Date)

    # Documents used
    resume_version_id = Column(Integer, ForeignKey("resume_versions.id"))

    # Contact information
    contact_person = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))

    # Notes and follow-ups
    notes = Column(Text)
    follow_up_date = Column(Date)

    # Interview tracking
    interview_dates = Column(JSON)  # [{date, type, notes}]

    # Outcome
    outcome_notes = Column(Text)
    rejection_reason = Column(String(255))
    offer_details = Column(JSON)

    # Match analysis
    match_score = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="job_applications")
    job = relationship("Job", back_populates="applications")
    cover_letter = relationship("CoverLetter", back_populates="job_application", uselist=False)
    interview_prep = relationship("InterviewPrep", back_populates="job_application", uselist=False)
