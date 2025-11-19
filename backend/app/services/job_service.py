from typing import Dict, Any, List, Optional
from .ai_service import ai_service


class JobService:
    """Service for job description analysis"""

    async def analyze_job_description(
        self,
        job_description: str,
        job_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Analyze a job description and extract key information"""

        system_prompt = """You are an expert at analyzing job descriptions.
Extract all relevant information including keywords, requirements, and responsibilities.
Identify which keywords are critical (appear multiple times) vs optional."""

        prompt = f"""Analyze this job description and extract structured information.

Job Description:
{job_description}

Source URL: {job_url or 'Not provided'}

Respond with JSON:
{{
    "title": "Job title",
    "company": "Company name",
    "location": "Location",
    "job_type": "full-time/part-time/contract",
    "experience_level": "entry/mid/senior/executive",
    "salary_range": "If mentioned",

    "keywords": {{
        "must_have": [
            {{"keyword": "Financial Modeling", "count": 5}},
            {{"keyword": "Excel", "count": 3}}
        ],
        "important": ["keyword1", "keyword2"],
        "optional": ["keyword3", "keyword4"]
    }},

    "requirements": [
        "Bachelor's degree in Finance or related field",
        "5+ years of experience",
        "Advanced Excel skills"
    ],

    "responsibilities": [
        "Develop financial models",
        "Prepare reports for stakeholders"
    ],

    "qualifications": [
        "Required qualification 1",
        "Preferred qualification 2"
    ],

    "soft_skills": [
        "Communication",
        "Analytical thinking",
        "Team collaboration"
    ],

    "benefits": [
        "Healthcare",
        "Remote work options"
    ],

    "red_flags": [
        "Any concerning aspects of the posting"
    ],

    "tips": [
        "Specific tips for applying to this role"
    ]
}}"""

        result = await ai_service.generate_json(prompt, system_prompt)
        return result

    async def compare_resume_to_job(
        self,
        resume_data: Dict[str, Any],
        job_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare a resume against analyzed job requirements"""

        prompt = f"""Compare this resume against the job requirements.

Job Requirements:
Keywords needed: {job_analysis.get('keywords', {})}
Requirements: {job_analysis.get('requirements', [])}
Qualifications: {job_analysis.get('qualifications', [])}
Soft skills: {job_analysis.get('soft_skills', [])}

Resume Summary:
{self._format_resume_summary(resume_data)}

Respond with JSON:
{{
    "match_score": 75,
    "keyword_matches": [
        {{"keyword": "Excel", "found": true, "location": "Skills section"}},
        {{"keyword": "Budgeting", "found": false, "suggestion": "Add if applicable"}}
    ],
    "requirement_matches": [
        {{"requirement": "5+ years experience", "met": true, "details": "Has 5 years"}},
        {{"requirement": "CFA certification", "met": false, "details": "Consider pursuing"}}
    ],
    "strengths": [
        "Strong match for core analytical skills",
        "Relevant industry experience"
    ],
    "gaps": [
        "Missing specific budgeting experience",
        "No mention of SAP"
    ],
    "recommendations": [
        "Add budgeting keywords if experience exists",
        "Highlight any ERP system experience",
        "Emphasize stakeholder communication examples"
    ]
}}"""

        return await ai_service.generate_json(prompt)

    async def suggest_similar_roles(self, job_description: str) -> Dict[str, Any]:
        """Suggest similar roles the candidate might also be interested in"""

        prompt = f"""Based on this job description, suggest similar roles the candidate might consider.

Job Description:
{job_description}

Respond with JSON:
{{
    "similar_roles": [
        {{
            "title": "Similar Job Title",
            "why_similar": "Why this is a good alternative",
            "key_differences": "What's different about this role",
            "search_keywords": ["keywords", "to", "search"]
        }}
    ]
}}"""

        return await ai_service.generate_json(prompt)

    def _format_resume_summary(self, resume_data: Dict[str, Any]) -> str:
        """Create a summary of resume for comparison"""
        sections = []

        # Experience summary
        if resume_data.get("work_experience"):
            years = len(resume_data["work_experience"])
            sections.append(f"Experience: {years} positions")

            # Extract key skills from experience
            all_tools = []
            for exp in resume_data["work_experience"]:
                if exp.get("tools_technologies"):
                    all_tools.extend(exp["tools_technologies"])
            if all_tools:
                sections.append(f"Tools from experience: {', '.join(set(all_tools))}")

        # Education
        if resume_data.get("education"):
            for edu in resume_data["education"]:
                sections.append(f"Education: {edu.get('degree', '')} from {edu.get('institution', '')}")

        # Skills
        if resume_data.get("skills"):
            skills = resume_data["skills"]
            if skills.get("technical"):
                sections.append(f"Technical skills: {', '.join(skills['technical'])}")
            if skills.get("soft"):
                sections.append(f"Soft skills: {', '.join(skills['soft'])}")
            if skills.get("certifications"):
                sections.append(f"Certifications: {', '.join(skills['certifications'])}")

        return "\n".join(sections)


# Singleton instance
job_service = JobService()
