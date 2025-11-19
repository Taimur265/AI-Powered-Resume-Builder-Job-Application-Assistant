from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import User, Resume, InterviewPrep, InterviewQuestion
from ..schemas.interview import (
    InterviewPrepCreate, InterviewPrepResponse, InterviewQuestionResponse,
    PracticeAnswer, PracticeAnswerFeedback
)
from ..services.interview_service import interview_service
from .auth import get_current_user

router = APIRouter(prefix="/interview", tags=["Interview Prep"])


@router.post("/prepare", response_model=InterviewPrepResponse)
async def create_interview_prep(
    prep_request: InterviewPrepCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate interview preparation guide"""
    # Get resume
    resume = db.query(Resume).filter(
        Resume.id == prep_request.resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Prepare resume data
    resume_data = {
        "personal_info": resume.personal_info,
        "professional_summary": resume.professional_summary,
        "work_experience": resume.work_experience,
        "education": resume.education,
        "skills": resume.skills
    }

    # Call AI service
    result = await interview_service.generate_interview_prep(
        resume_data=resume_data,
        job_description=prep_request.job_description,
        interview_type=prep_request.interview_type,
        company_name=prep_request.company_name,
        interviewer_role=prep_request.interviewer_role,
        known_questions=prep_request.known_questions,
        weak_areas=prep_request.weak_areas
    )

    # Save interview prep
    db_prep = InterviewPrep(
        user_id=current_user.id,
        interview_type=prep_request.interview_type,
        company_name=prep_request.company_name,
        job_title=resume.target_job_title,
        interviewer_role=prep_request.interviewer_role,
        known_questions=prep_request.known_questions,
        weak_areas=prep_request.weak_areas,
        key_numbers=result.get("key_numbers", []),
        key_achievements=result.get("key_achievements", []),
        company_research=result.get("company_research", []),
        questions_to_ask=result.get("questions_to_ask", [])
    )

    db.add(db_prep)
    db.commit()
    db.refresh(db_prep)

    # Save questions
    questions_response = []
    for q_data in result.get("questions", []):
        db_question = InterviewQuestion(
            interview_prep_id=db_prep.id,
            question=q_data.get("question", ""),
            category=q_data.get("category", ""),
            likelihood=q_data.get("likelihood", 50),
            suggested_answer=q_data.get("suggested_answer", ""),
            answer_structure=q_data.get("answer_structure"),
            why_it_works=q_data.get("why_it_works", []),
            follow_up_questions=q_data.get("follow_up_questions", []),
            practice_tips=q_data.get("practice_tips", []),
            is_gap_alert=q_data.get("is_gap_alert", False),
            bridging_strategy=q_data.get("bridging_strategy")
        )
        db.add(db_question)
        db.commit()
        db.refresh(db_question)

        questions_response.append(InterviewQuestionResponse(
            id=db_question.id,
            question=db_question.question,
            category=db_question.category,
            likelihood=db_question.likelihood,
            suggested_answer=db_question.suggested_answer,
            answer_structure=db_question.answer_structure,
            why_it_works=db_question.why_it_works or [],
            follow_up_questions=db_question.follow_up_questions or [],
            practice_tips=db_question.practice_tips or [],
            is_gap_alert=db_question.is_gap_alert,
            bridging_strategy=db_question.bridging_strategy,
            user_answer=db_question.user_answer,
            times_practiced=db_question.times_practiced,
            user_confidence=db_question.user_confidence
        ))

    return InterviewPrepResponse(
        id=db_prep.id,
        interview_type=db_prep.interview_type,
        company_name=db_prep.company_name,
        job_title=db_prep.job_title,
        estimated_duration=result.get("estimated_duration", "60 minutes"),
        questions=questions_response,
        questions_to_ask=db_prep.questions_to_ask or [],
        key_numbers=db_prep.key_numbers or [],
        key_achievements=db_prep.key_achievements or [],
        company_research=db_prep.company_research or [],
        created_at=db_prep.created_at
    )


@router.get("/list", response_model=List[InterviewPrepResponse])
async def list_interview_preps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all interview preparations for current user"""
    preps = db.query(InterviewPrep).filter(InterviewPrep.user_id == current_user.id).all()

    result = []
    for prep in preps:
        questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.interview_prep_id == prep.id
        ).all()

        questions_response = [
            InterviewQuestionResponse(
                id=q.id,
                question=q.question,
                category=q.category,
                likelihood=q.likelihood,
                suggested_answer=q.suggested_answer,
                answer_structure=q.answer_structure,
                why_it_works=q.why_it_works or [],
                follow_up_questions=q.follow_up_questions or [],
                practice_tips=q.practice_tips or [],
                is_gap_alert=q.is_gap_alert,
                bridging_strategy=q.bridging_strategy,
                user_answer=q.user_answer,
                times_practiced=q.times_practiced,
                user_confidence=q.user_confidence
            )
            for q in questions
        ]

        result.append(InterviewPrepResponse(
            id=prep.id,
            interview_type=prep.interview_type,
            company_name=prep.company_name,
            job_title=prep.job_title,
            estimated_duration="60 minutes",
            questions=questions_response,
            questions_to_ask=prep.questions_to_ask or [],
            key_numbers=prep.key_numbers or [],
            key_achievements=prep.key_achievements or [],
            company_research=prep.company_research or [],
            created_at=prep.created_at
        ))

    return result


@router.post("/practice", response_model=PracticeAnswerFeedback)
async def practice_answer(
    practice: PracticeAnswer,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a practice answer and get feedback"""
    question = db.query(InterviewQuestion).filter(
        InterviewQuestion.id == practice.question_id
    ).first()

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )

    # Get feedback from AI
    result = await interview_service.evaluate_practice_answer(
        question=question.question,
        suggested_answer=question.suggested_answer,
        user_answer=practice.user_answer,
        category=question.category
    )

    # Update question with user's answer
    question.user_answer = practice.user_answer
    question.times_practiced += 1
    db.commit()

    return PracticeAnswerFeedback(
        relevance_score=result.get("relevance_score", 5),
        specificity_score=result.get("specificity_score", 5),
        quantification_score=result.get("quantification_score", 5),
        structure_score=result.get("structure_score", 5),
        length_score=result.get("length_score", 5),
        overall_score=result.get("overall_score", 50),
        feedback=result.get("feedback", ""),
        suggestions=result.get("suggestions", [])
    )


@router.delete("/{prep_id}")
async def delete_interview_prep(
    prep_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an interview preparation"""
    prep = db.query(InterviewPrep).filter(
        InterviewPrep.id == prep_id,
        InterviewPrep.user_id == current_user.id
    ).first()

    if not prep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview prep not found"
        )

    db.delete(prep)
    db.commit()

    return {"message": "Interview prep deleted successfully"}
