from typing import Dict, Any, List, Optional
from .ai_service import ai_service


class CoverLetterService:
    """Service for generating personalized cover letters"""

    async def generate_cover_letter(
        self,
        resume_data: Dict[str, Any],
        job_description: str,
        company_name: str,
        job_title: str,
        tone: str = "professional",
        length: str = "standard",
        why_company: Optional[str] = None,
        why_role: Optional[str] = None,
        key_achievement: Optional[str] = None,
        hiring_manager: Optional[str] = None,
        special_circumstances: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Generate a personalized cover letter"""

        length_words = {
            "short": "200-250 words",
            "standard": "300-350 words",
            "detailed": "400-450 words"
        }

        tone_instructions = {
            "professional": "formal and professional tone",
            "confident": "confident and assertive tone",
            "enthusiastic": "enthusiastic and energetic tone",
            "conversational": "warm and conversational tone"
        }

        system_prompt = """You are an expert cover letter writer who creates personalized, compelling letters.

Structure:
Paragraph 1: Hook + Position - Attention-grabbing opening, specific role/company, brief value statement
Paragraph 2: Why Qualified - 2-3 relevant achievements with quantified results matching job requirements
Paragraph 3: Why This Company - Company-specific knowledge, cultural alignment, genuine enthusiasm
Paragraph 4: Call to Action - Interview request, availability, thank you

Guidelines:
- Use specific examples from the resume
- Reference actual details from the job description
- Include company research when provided
- Quantify achievements where possible
- Keep it focused and relevant
- Avoid generic phrases"""

        # Build special circumstances section
        circumstances_text = ""
        if special_circumstances:
            if special_circumstances.get("career_change"):
                circumstances_text += f"\nAddress career change: {special_circumstances['career_change']}"
            if special_circumstances.get("employment_gap"):
                circumstances_text += f"\nAddress employment gap: {special_circumstances['employment_gap']}"
            if special_circumstances.get("relocation"):
                circumstances_text += f"\nMention relocation: {special_circumstances['relocation']}"
            if special_circumstances.get("referral"):
                circumstances_text += f"\nMention referral from: {special_circumstances['referral']}"

        prompt = f"""Generate a cover letter with these specifications:

Company: {company_name}
Position: {job_title}
Tone: {tone_instructions.get(tone, 'professional tone')}
Length: {length_words.get(length, '300-350 words')}
Hiring Manager: {hiring_manager or 'Hiring Manager'}

Job Description:
{job_description}

Candidate's Resume:
{self._format_resume_for_letter(resume_data)}

User's Notes:
- Why this company: {why_company or 'Not provided - use general enthusiasm'}
- Why this role: {why_role or 'Not provided - match skills to requirements'}
- Key achievement to highlight: {key_achievement or 'Select most relevant from resume'}
{circumstances_text}

Respond with JSON:
{{
    "content": "Full cover letter text with proper paragraphs",
    "word_count": 325,
    "personalization_score": 85,
    "alternative_openings": [
        "Alternative opening 1",
        "Alternative opening 2",
        "Alternative opening 3"
    ],
    "achievements_highlighted": [
        "Achievement 1 used in letter",
        "Achievement 2 used in letter"
    ],
    "company_research_used": [
        "Company fact/value referenced"
    ]
}}"""

        result = await ai_service.generate_json(prompt, system_prompt)
        return result

    async def regenerate_section(
        self,
        current_letter: str,
        section: str,
        instruction: str
    ) -> Dict[str, Any]:
        """Regenerate a specific section of the cover letter"""

        prompt = f"""Modify this cover letter's {section} based on the instruction.

Current Cover Letter:
{current_letter}

Instruction: {instruction}

Respond with JSON:
{{
    "modified_content": "Full cover letter with the {section} modified",
    "changes_made": "Description of what was changed"
}}"""

        return await ai_service.generate_json(prompt)

    async def adjust_tone(self, cover_letter: str, new_tone: str) -> Dict[str, Any]:
        """Adjust the tone of an existing cover letter"""

        prompt = f"""Rewrite this cover letter with a {new_tone} tone while keeping the same content and structure.

Current Letter:
{cover_letter}

Respond with JSON:
{{
    "content": "Full rewritten cover letter",
    "tone_adjustments": ["What was changed to achieve the new tone"]
}}"""

        return await ai_service.generate_json(prompt)

    async def make_concise(self, cover_letter: str, target_words: int = 250) -> Dict[str, Any]:
        """Shorten a cover letter while keeping key points"""

        prompt = f"""Shorten this cover letter to approximately {target_words} words while keeping the most impactful content.

Current Letter:
{cover_letter}

Respond with JSON:
{{
    "content": "Shortened cover letter",
    "word_count": {target_words},
    "removed_content": ["What was removed and why"]
}}"""

        return await ai_service.generate_json(prompt)

    def _format_resume_for_letter(self, resume_data: Dict[str, Any]) -> str:
        """Format resume data for cover letter generation"""
        sections = []

        # Personal info
        if resume_data.get("personal_info"):
            info = resume_data["personal_info"]
            name = info.get('full_name', 'Candidate')
            title = info.get('professional_title', '')
            sections.append(f"Candidate: {name}, {title}")

        # Summary
        if resume_data.get("professional_summary"):
            sections.append(f"\nSummary: {resume_data['professional_summary']}")

        # Key experience
        if resume_data.get("work_experience"):
            sections.append("\nRelevant Experience:")
            for exp in resume_data["work_experience"][:3]:  # Top 3 experiences
                sections.append(f"\n{exp.get('title', '')} at {exp.get('company', '')}")
                if exp.get("achievements"):
                    sections.append(f"Key achievements: {exp['achievements']}")

        # Key skills
        if resume_data.get("skills"):
            skills = resume_data["skills"]
            all_skills = []
            if skills.get("technical"):
                all_skills.extend(skills["technical"][:5])
            if skills.get("soft"):
                all_skills.extend(skills["soft"][:3])
            if all_skills:
                sections.append(f"\nKey skills: {', '.join(all_skills)}")

        return "\n".join(sections)


# Singleton instance
cover_letter_service = CoverLetterService()
