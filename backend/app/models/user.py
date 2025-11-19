from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50))
    location = Column(String(255))
    linkedin_url = Column(String(500))
    portfolio_url = Column(String(500))
    professional_title = Column(String(255))

    # Subscription
    subscription_tier = Column(String(50), default="free")  # free, pro, lifetime
    subscription_expires = Column(DateTime)

    # Usage tracking
    resumes_created = Column(Integer, default=0)
    cover_letters_generated = Column(Integer, default=0)
    jobs_tailored = Column(Integer, default=0)

    # Preferences
    preferred_language = Column(String(10), default="en")
    date_format = Column(String(20), default="DD/MM/YYYY")

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    cover_letters = relationship("CoverLetter", back_populates="user", cascade="all, delete-orphan")
    job_applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    interview_preps = relationship("InterviewPrep", back_populates="user", cascade="all, delete-orphan")
