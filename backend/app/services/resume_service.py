from typing import Dict, Any, List
from .ai_service import ai_service


class ResumeService:
    """Service for resume optimization and tailoring"""

    async def optimize_resume(self, resume_data: Dict[str, Any], target_job: str = None, industry: str = None) -> Dict[str, Any]:
        """Optimize resume content with AI enhancement"""

        system_prompt = """You are an expert resume writer and ATS optimization specialist.
Your task is to enhance resume content to be more impactful, quantified, and keyword-optimized.

Guidelines:
- Transform weak bullet points into strong, quantified achievements
- Use action verbs at the start of each bullet
- Add metrics wherever possible (%, $, numbers)
- Incorporate industry-relevant keywords naturally
- Keep bullets concise but impactful (1-2 lines)
- Ensure ATS compatibility"""

        prompt = f"""Optimize this resume for {target_job or 'general professional roles'} in {industry or 'various industries'}.

Current Resume:
{self._format_resume_for_prompt(resume_data)}

Respond with JSON containing:
{{
    "enhanced_summary": "Improved professional summary",
    "enhanced_experience": [
        {{
            "company": "Company name",
            "title": "Job title",
            "bullets": ["Enhanced bullet 1", "Enhanced bullet 2", ...]
        }}
    ],
    "ats_score": 85,
    "keywords_added": ["keyword1", "keyword2"],
    "keywords_missing": ["missing1", "missing2"],
    "keywords_optional": ["optional1"],
    "improvements_made": ["Improvement 1", "Improvement 2"]
}}"""

        result = await ai_service.generate_json(prompt, system_prompt)
        return result

    async def tailor_resume(
        self,
        resume_data: Dict[str, Any],
        job_description: str,
        company_name: str = None,
        customization_level: str = "medium"
    ) -> Dict[str, Any]:
        """Tailor resume to specific job description"""

        system_prompt = """You are an expert at tailoring resumes to specific job descriptions.
Your goal is to maximize the match score while maintaining authenticity.

Guidelines:
- Analyze keywords in the job description
- Reorder and rephrase content to match requirements
- Use the same terminology as the job posting
- Highlight most relevant experience first
- Add missing keywords where genuinely applicable
- Never fabricate experience or skills"""

        prompt = f"""Tailor this resume for the following job at {company_name or 'the company'}.

Customization Level: {customization_level}
- light: keyword optimization only
- medium: reorder + keywords
- heavy: rewrite bullets + reorder + keywords

Job Description:
{job_description}

Current Resume:
{self._format_resume_for_prompt(resume_data)}

Respond with JSON:
{{
    "original_match_score": 65,
    "new_match_score": 91,
    "keyword_analysis": [
        {{"keyword": "Financial Modeling", "in_jd_count": 5, "in_resume": true}},
        {{"keyword": "Budgeting", "in_jd_count": 4, "in_resume": false}}
    ],
    "requirement_matches": [
        {{"requirement": "Bachelor's degree", "matched": true, "notes": null}},
        {{"requirement": "5+ years experience", "matched": true, "notes": "You have 5 years"}}
    ],
    "changes": {{
        "summary": {{
            "before": "Original summary",
            "after": "Tailored summary"
        }},
        "experience": [
            {{
                "company": "Company",
                "before": "Original bullet",
                "after": "Tailored bullet"
            }}
        ],
        "skills_reordered": ["Skill1", "Skill2"]
    }},
    "tailored_summary": "Full tailored summary text",
    "tailored_experience": [
        {{
            "company": "Company",
            "title": "Title",
            "bullets": ["Tailored bullet 1", "Tailored bullet 2"]
        }}
    ],
    "tailored_skills": {{
        "technical": ["Skill1", "Skill2"],
        "soft": ["Soft1", "Soft2"]
    }}
}}"""

        result = await ai_service.generate_json(prompt, system_prompt)
        return result

    async def quantify_achievements(self, achievement_text: str) -> Dict[str, Any]:
        """Help user add metrics to achievements"""

        prompt = f"""The user wrote this achievement:
"{achievement_text}"

Suggest questions to help them quantify it, and provide an example of how it could be written with metrics.

Respond with JSON:
{{
    "questions": [
        "How many customers did you serve monthly?",
        "What was the satisfaction rate?",
        "By what percentage did you reduce churn?"
    ],
    "example_quantified": "Resolved 50+ customer escalations monthly with 94% satisfaction rate, reducing churn by 15%",
    "metrics_to_consider": ["volume", "percentage improvement", "time saved", "revenue impact"]
}}"""

        return await ai_service.generate_json(prompt)

    async def suggest_keywords(self, job_title: str, industry: str) -> Dict[str, Any]:
        """Suggest relevant keywords for a job/industry"""

        prompt = f"""Suggest ATS-friendly keywords for a {job_title} position in {industry}.

Respond with JSON:
{{
    "must_have_keywords": ["keyword1", "keyword2"],
    "important_keywords": ["keyword3", "keyword4"],
    "action_verbs": ["Led", "Developed", "Implemented"],
    "industry_terms": ["term1", "term2"],
    "soft_skills": ["communication", "leadership"]
}}"""

        return await ai_service.generate_json(prompt)

    def _format_resume_for_prompt(self, resume_data: Dict[str, Any]) -> str:
        """Format resume data into readable text for AI prompt"""
        sections = []

        # Personal info
        if resume_data.get("personal_info"):
            info = resume_data["personal_info"]
            sections.append(f"Name: {info.get('full_name', 'N/A')}")
            sections.append(f"Title: {info.get('professional_title', 'N/A')}")

        # Summary
        if resume_data.get("professional_summary"):
            sections.append(f"\nProfessional Summary:\n{resume_data['professional_summary']}")

        # Experience
        if resume_data.get("work_experience"):
            sections.append("\nWork Experience:")
            for exp in resume_data["work_experience"]:
                sections.append(f"\n{exp.get('company', '')} - {exp.get('title', '')}")
                sections.append(f"{exp.get('start_date', '')} - {exp.get('end_date', 'Present')}")
                if exp.get("responsibilities"):
                    sections.append(f"Responsibilities:\n{exp['responsibilities']}")
                if exp.get("achievements"):
                    sections.append(f"Achievements:\n{exp['achievements']}")

        # Education
        if resume_data.get("education"):
            sections.append("\nEducation:")
            for edu in resume_data["education"]:
                sections.append(f"{edu.get('degree', '')} - {edu.get('institution', '')} ({edu.get('year', '')})")

        # Skills
        if resume_data.get("skills"):
            skills = resume_data["skills"]
            sections.append("\nSkills:")
            if skills.get("technical"):
                sections.append(f"Technical: {', '.join(skills['technical'])}")
            if skills.get("soft"):
                sections.append(f"Soft Skills: {', '.join(skills['soft'])}")
            if skills.get("certifications"):
                sections.append(f"Certifications: {', '.join(skills['certifications'])}")

        return "\n".join(sections)


# Singleton instance
resume_service = ResumeService()
