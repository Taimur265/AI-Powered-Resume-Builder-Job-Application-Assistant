from typing import Dict, Any, List, Optional
from .ai_service import ai_service


class InterviewService:
    """Service for interview preparation and practice"""

    async def generate_interview_prep(
        self,
        resume_data: Dict[str, Any],
        job_description: str,
        interview_type: str,
        company_name: Optional[str] = None,
        interviewer_role: Optional[str] = None,
        known_questions: Optional[List[str]] = None,
        weak_areas: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Generate comprehensive interview preparation guide"""

        system_prompt = """You are an expert interview coach who helps candidates prepare thoroughly.

For each question, provide:
- The actual question
- Category (opener, behavioral, technical, company-specific)
- Likelihood percentage
- Detailed suggested answer with specific examples
- Why the answer works
- Follow-up questions to prepare for
- Practice tips

For behavioral questions, use STAR format (Situation, Task, Action, Result).
For technical questions, demonstrate knowledge depth.
For gap questions, provide bridging strategies."""

        prompt = f"""Generate an interview preparation guide.

Interview Type: {interview_type}
Company: {company_name or 'Not specified'}
Interviewer Role: {interviewer_role or 'Not specified'}

Job Description:
{job_description}

Candidate's Resume:
{self._format_resume_for_interview(resume_data)}

Known Questions to Include: {known_questions or 'None provided'}
Weak Areas to Address: {weak_areas or 'None specified'}

Generate 15-20 likely questions with detailed preparation.

Respond with JSON:
{{
    "estimated_duration": "60 minutes",
    "questions": [
        {{
            "question": "Tell me about yourself",
            "category": "opener",
            "likelihood": 99,
            "suggested_answer": "Detailed 60-90 second answer using candidate's actual experience...",
            "answer_structure": {{
                "situation": "Context if STAR format",
                "task": "Task if STAR format",
                "action": "Actions taken",
                "result": "Quantified results"
            }},
            "why_it_works": [
                "Opens with relevant title and experience",
                "Quantifies impact",
                "Connects to target role"
            ],
            "follow_up_questions": [
                "Why are you leaving your current role?",
                "What interests you most about this position?"
            ],
            "practice_tips": [
                "Time yourself - stay under 90 seconds",
                "Practice natural delivery"
            ],
            "is_gap_alert": false,
            "bridging_strategy": null
        }}
    ],
    "questions_to_ask": [
        {{
            "question": "What does success look like in this role in the first 90 days?",
            "why_good": "Shows results-orientation and helps you prepare"
        }}
    ],
    "key_numbers": [
        "5 years experience",
        "40+ projects evaluated annually",
        "$500M in investments"
    ],
    "key_achievements": [
        "Assessment framework development",
        "Cross-functional collaboration success"
    ],
    "company_research": [
        "Recent initiatives to research",
        "Company values to reference"
    ]
}}"""

        result = await ai_service.generate_json(prompt, system_prompt)
        return result

    async def evaluate_practice_answer(
        self,
        question: str,
        suggested_answer: str,
        user_answer: str,
        category: str
    ) -> Dict[str, Any]:
        """Evaluate user's practice answer and provide feedback"""

        system_prompt = """You are an interview coach evaluating practice answers.
Be constructive but honest. Provide specific, actionable feedback."""

        prompt = f"""Evaluate this practice interview answer.

Question: {question}
Category: {category}

Suggested Answer:
{suggested_answer}

User's Answer:
{user_answer}

Score each aspect 1-10 and provide specific feedback.

Respond with JSON:
{{
    "relevance_score": 8,
    "specificity_score": 7,
    "quantification_score": 6,
    "structure_score": 8,
    "length_score": 9,
    "overall_score": 76,
    "feedback": "Overall assessment of the answer...",
    "strengths": [
        "What they did well"
    ],
    "suggestions": [
        "Specific improvement 1",
        "Specific improvement 2"
    ],
    "improved_version": "How their answer could be better while keeping their style..."
}}"""

        return await ai_service.generate_json(prompt, system_prompt)

    async def generate_followup_questions(
        self,
        original_question: str,
        user_answer: str
    ) -> Dict[str, Any]:
        """Generate likely follow-up questions based on user's answer"""

        prompt = f"""Based on this interview exchange, generate likely follow-up questions.

Original Question: {original_question}

Candidate's Answer: {user_answer}

Respond with JSON:
{{
    "follow_ups": [
        {{
            "question": "Follow-up question",
            "why_asked": "Why interviewer might ask this",
            "suggested_approach": "How to answer"
        }}
    ]
}}"""

        return await ai_service.generate_json(prompt)

    async def generate_questions_for_weak_area(
        self,
        weak_area: str,
        resume_data: Dict[str, Any],
        job_description: str
    ) -> Dict[str, Any]:
        """Generate extra questions for areas the candidate is nervous about"""

        prompt = f"""The candidate is nervous about: {weak_area}

Generate 5 tough questions about this area and provide strong answers using their background.

Job Description:
{job_description}

Candidate Background:
{self._format_resume_for_interview(resume_data)}

Respond with JSON:
{{
    "questions": [
        {{
            "question": "Tough question about the weak area",
            "difficulty": "hard",
            "suggested_answer": "How to handle this question well...",
            "bridging_strategy": "How to redirect to strengths",
            "practice_tips": ["Specific tips for this question"]
        }}
    ]
}}"""

        return await ai_service.generate_json(prompt)

    def _format_resume_for_interview(self, resume_data: Dict[str, Any]) -> str:
        """Format resume data for interview prep prompts"""
        sections = []

        # Personal info
        if resume_data.get("personal_info"):
            info = resume_data["personal_info"]
            sections.append(f"Candidate: {info.get('full_name', 'N/A')}")
            sections.append(f"Current Title: {info.get('professional_title', 'N/A')}")

        # Summary
        if resume_data.get("professional_summary"):
            sections.append(f"\nProfessional Summary:\n{resume_data['professional_summary']}")

        # Experience with achievements
        if resume_data.get("work_experience"):
            sections.append("\nWork Experience:")
            for exp in resume_data["work_experience"]:
                sections.append(f"\n{exp.get('company', '')} - {exp.get('title', '')}")
                sections.append(f"Duration: {exp.get('start_date', '')} - {exp.get('end_date', 'Present')}")
                if exp.get("responsibilities"):
                    sections.append(f"Responsibilities: {exp['responsibilities']}")
                if exp.get("achievements"):
                    sections.append(f"Key Achievements: {exp['achievements']}")
                if exp.get("tools_technologies"):
                    sections.append(f"Tools: {', '.join(exp['tools_technologies'])}")

        # Education
        if resume_data.get("education"):
            sections.append("\nEducation:")
            for edu in resume_data["education"]:
                sections.append(f"{edu.get('degree', '')} from {edu.get('institution', '')} ({edu.get('year', '')})")

        # Skills
        if resume_data.get("skills"):
            skills = resume_data["skills"]
            if skills.get("technical"):
                sections.append(f"\nTechnical Skills: {', '.join(skills['technical'])}")
            if skills.get("certifications"):
                sections.append(f"Certifications: {', '.join(skills['certifications'])}")

        return "\n".join(sections)


# Singleton instance
interview_service = InterviewService()
