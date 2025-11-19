from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Resume metadata
    name = Column(String(255), default="My Resume")
    is_master = Column(Boolean, default=False)
    template = Column(String(100), default="professional-classic")

    # Personal Info (stored in resume for versioning)
    personal_info = Column(JSON)  # {full_name, email, phone, location, linkedin, portfolio, title}

    # Career Context
    target_job_title = Column(String(255))
    experience_level = Column(String(50))  # entry, mid, senior, executive
    industry = Column(String(100))
    career_situation = Column(String(100))  # employed, laid-off, career-changer, graduate, gap, freelancer

    # Content Sections (JSON for flexibility)
    professional_summary = Column(Text)
    work_experience = Column(JSON)  # [{company, title, location, start, end, responsibilities, achievements, tools}]
    education = Column(JSON)  # [{degree, institution, year, gpa, coursework, achievements}]
    skills = Column(JSON)  # {technical: [], soft: [], languages: [], certifications: []}
    projects = Column(JSON)  # [{name, description, technologies, link}]
    additional_sections = Column(JSON)  # {publications: [], volunteer: [], awards: [], interests: []}

    # Customization
    color_scheme = Column(String(50), default="default")
    font_family = Column(String(100), default="default")

    # AI Analysis Results
    ats_score = Column(Integer)
    keywords_present = Column(JSON)
    keywords_missing = Column(JSON)
    improvements_made = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="resumes")
    versions = relationship("ResumeVersion", back_populates="resume", cascade="all, delete-orphan")


class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)

    version_name = Column(String(255))  # e.g., "Tailored for NBP Senior Analyst"
    job_id = Column(Integer, ForeignKey("job_applications.id"))

    # Snapshot of resume content at this version
    content_snapshot = Column(JSON)

    # Tailoring details
    tailored_for_company = Column(String(255))
    tailored_for_role = Column(String(255))
    match_score = Column(Integer)
    changes_made = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    resume = relationship("Resume", back_populates="versions")
