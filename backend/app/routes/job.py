from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import date

from ..database import get_db
from ..models import User, Job, JobApplication
from ..schemas.job import (
    JobAnalyze, JobAnalyzeResponse, JobApplicationCreate,
    JobApplicationResponse, JobApplicationUpdate, ApplicationAnalytics
)
from ..services.job_service import job_service
from .auth import get_current_user

router = APIRouter(prefix="/job", tags=["Job & Applications"])


@router.post("/analyze", response_model=JobAnalyzeResponse)
async def analyze_job(
    job_request: JobAnalyze,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze a job description"""
    result = await job_service.analyze_job_description(
        job_request.job_description,
        job_request.job_url
    )

    # Save job to database
    db_job = Job(
        title=result.get("title", "Unknown"),
        company=result.get("company", "Unknown"),
        location=result.get("location"),
        job_type=result.get("job_type"),
        experience_level=result.get("experience_level"),
        salary_range=result.get("salary_range"),
        description=job_request.job_description,
        requirements=result.get("requirements", []),
        responsibilities=result.get("responsibilities", []),
        keywords_extracted=result.get("keywords", {}),
        skills_required=result.get("soft_skills", []),
        qualifications=result.get("qualifications", []),
        source_url=job_request.job_url
    )

    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    return JobAnalyzeResponse(
        title=db_job.title,
        company=db_job.company,
        location=db_job.location,
        keywords=result.get("keywords", {"must_have": [], "important": [], "optional": []}),
        requirements=db_job.requirements or [],
        responsibilities=db_job.responsibilities or [],
        qualifications=db_job.qualifications or [],
        soft_skills=result.get("soft_skills", []),
        job_id=db_job.id
    )


@router.post("/application", response_model=JobApplicationResponse)
async def create_application(
    app_request: JobApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new job application"""
    db_app = JobApplication(
        user_id=current_user.id,
        company_name=app_request.company_name,
        job_title=app_request.job_title,
        location=app_request.location,
        salary_range=app_request.salary_range,
        job_url=app_request.job_url,
        job_id=app_request.job_id,
        resume_version_id=app_request.resume_version_id,
        applied_date=app_request.applied_date or date.today(),
        contact_person=app_request.contact_person,
        contact_email=app_request.contact_email,
        notes=app_request.notes,
        status="applied"
    )

    db.add(db_app)
    db.commit()
    db.refresh(db_app)

    return db_app


@router.get("/applications", response_model=List[JobApplicationResponse])
async def list_applications(
    status: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all job applications for current user"""
    query = db.query(JobApplication).filter(JobApplication.user_id == current_user.id)

    if status:
        query = query.filter(JobApplication.status == status)

    applications = query.order_by(JobApplication.created_at.desc()).all()
    return applications


@router.get("/application/{app_id}", response_model=JobApplicationResponse)
async def get_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific job application"""
    app = db.query(JobApplication).filter(
        JobApplication.id == app_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    return app


@router.put("/application/{app_id}", response_model=JobApplicationResponse)
async def update_application(
    app_id: int,
    update_data: JobApplicationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a job application"""
    app = db.query(JobApplication).filter(
        JobApplication.id == app_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    if update_data.status:
        app.status = update_data.status
    if update_data.response_date:
        app.response_date = update_data.response_date
    if update_data.follow_up_date:
        app.follow_up_date = update_data.follow_up_date
    if update_data.notes:
        app.notes = update_data.notes
    if update_data.interview_dates:
        app.interview_dates = update_data.interview_dates
    if update_data.outcome_notes:
        app.outcome_notes = update_data.outcome_notes
    if update_data.rejection_reason:
        app.rejection_reason = update_data.rejection_reason
    if update_data.offer_details:
        app.offer_details = update_data.offer_details

    db.commit()
    db.refresh(app)

    return app


@router.get("/analytics", response_model=ApplicationAnalytics)
async def get_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get job application analytics"""
    apps = db.query(JobApplication).filter(JobApplication.user_id == current_user.id).all()

    total = len(apps)
    if total == 0:
        return ApplicationAnalytics(
            total_applications=0,
            response_rate=0,
            interview_rate=0,
            offer_rate=0,
            avg_response_days=None,
            by_status={},
            by_month=[],
            top_performing_resumes=[]
        )

    # Calculate metrics
    responded = len([a for a in apps if a.status != "applied"])
    interviewed = len([a for a in apps if a.status in ["interview", "offer", "accepted"]])
    offers = len([a for a in apps if a.status in ["offer", "accepted"]])

    # Response time
    response_times = []
    for app in apps:
        if app.response_date and app.applied_date:
            days = (app.response_date - app.applied_date).days
            response_times.append(days)

    avg_response = sum(response_times) / len(response_times) if response_times else None

    # By status
    by_status = {}
    for app in apps:
        by_status[app.status] = by_status.get(app.status, 0) + 1

    # By month
    by_month = {}
    for app in apps:
        if app.applied_date:
            month_key = app.applied_date.strftime("%Y-%m")
            by_month[month_key] = by_month.get(month_key, 0) + 1

    by_month_list = [{"month": k, "count": v} for k, v in sorted(by_month.items())]

    return ApplicationAnalytics(
        total_applications=total,
        response_rate=round(responded / total * 100, 1) if total > 0 else 0,
        interview_rate=round(interviewed / total * 100, 1) if total > 0 else 0,
        offer_rate=round(offers / total * 100, 1) if total > 0 else 0,
        avg_response_days=round(avg_response, 1) if avg_response else None,
        by_status=by_status,
        by_month=by_month_list,
        top_performing_resumes=[]
    )


@router.delete("/application/{app_id}")
async def delete_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a job application"""
    app = db.query(JobApplication).filter(
        JobApplication.id == app_id,
        JobApplication.user_id == current_user.id
    ).first()

    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )

    db.delete(app)
    db.commit()

    return {"message": "Application deleted successfully"}
