from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_application_id = Column(Integer, ForeignKey("job_applications.id"))

    # Target information
    company_name = Column(String(255), nullable=False)
    job_title = Column(String(255), nullable=False)
    hiring_manager_name = Column(String(255))

    # Generation parameters
    tone = Column(String(50), default="professional")  # professional, confident, enthusiastic, conversational
    length = Column(String(50), default="standard")  # short, standard, detailed

    # Content
    content = Column(Text, nullable=False)

    # User inputs for personalization
    why_company = Column(Text)
    why_role = Column(Text)
    key_achievement = Column(Text)
    special_circumstances = Column(JSON)  # {career_change: "", gap: "", relocation: "", referral: ""}

    # AI metadata
    personalization_score = Column(Integer)
    alternative_openings = Column(JSON)
    company_research_used = Column(JSON)
    achievements_highlighted = Column(JSON)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="cover_letters")
    job_application = relationship("JobApplication", back_populates="cover_letter")
