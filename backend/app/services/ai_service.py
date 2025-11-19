import json
from typing import Dict, Any, List, Optional
from ..config import settings

# Try to import AI providers
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class AIService:
    """Service for AI-powered text generation and analysis"""

    def __init__(self):
        self.provider = settings.ai_provider

        if self.provider == "openai" and OPENAI_AVAILABLE:
            self.client = openai.OpenAI(api_key=settings.openai_api_key)
        elif self.provider == "anthropic" and ANTHROPIC_AVAILABLE:
            self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        else:
            self.client = None

    async def generate(self, prompt: str, system_prompt: str = "", max_tokens: int = 2000) -> str:
        """Generate text using configured AI provider"""
        if not self.client:
            # Return mock response for demo/testing
            return self._mock_response(prompt)

        try:
            if self.provider == "openai":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = self.client.chat.completions.create(
                    model="gpt-4-turbo-preview",
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.7
                )
                return response.choices[0].message.content

            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=max_tokens,
                    system=system_prompt if system_prompt else "You are a helpful assistant.",
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text

        except Exception as e:
            print(f"AI generation error: {e}")
            return self._mock_response(prompt)

    async def generate_json(self, prompt: str, system_prompt: str = "") -> Dict[str, Any]:
        """Generate and parse JSON response"""
        json_system = system_prompt + "\n\nIMPORTANT: Respond ONLY with valid JSON, no markdown or extra text."

        response = await self.generate(prompt, json_system)

        # Clean up response
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]

        try:
            return json.loads(response.strip())
        except json.JSONDecodeError:
            return {"error": "Failed to parse AI response", "raw": response}

    def _mock_response(self, prompt: str) -> str:
        """Return mock responses for demo/testing without API keys"""
        if "optimize" in prompt.lower() or "enhance" in prompt.lower():
            return json.dumps({
                "enhanced_summary": "Results-driven professional with proven expertise in delivering high-impact solutions. Demonstrated track record of success through quantified achievements and cross-functional collaboration.",
                "enhanced_bullets": [
                    "Led cross-functional team of 8 members to deliver project 2 weeks ahead of schedule, resulting in 15% cost savings",
                    "Implemented process improvements that increased efficiency by 40% and reduced errors by 25%",
                    "Managed portfolio of projects totaling $2M in annual budget with 98% on-time delivery rate"
                ],
                "ats_score": 85,
                "keywords_added": ["cross-functional", "stakeholder management", "process improvement", "ROI"],
                "keywords_missing": ["agile", "data-driven", "strategic planning"]
            })
        elif "cover letter" in prompt.lower():
            return json.dumps({
                "content": "Dear Hiring Manager,\n\nI am writing to express my strong interest in the position at your company. With my background in delivering results-driven solutions, I am confident in my ability to contribute to your team's success.\n\nIn my current role, I have demonstrated expertise in managing complex projects and driving measurable outcomes. I increased efficiency by 40% through process improvements and led cross-functional teams to deliver projects ahead of schedule.\n\nI am particularly drawn to your company's commitment to innovation and growth. I would welcome the opportunity to discuss how my skills can contribute to your objectives.\n\nThank you for considering my application.\n\nSincerely,\n[Name]",
                "word_count": 115,
                "personalization_score": 75,
                "alternative_openings": [
                    "Your recent initiative caught my attention...",
                    "With a proven track record in...",
                    "I am excited to apply for..."
                ]
            })
        elif "interview" in prompt.lower():
            return json.dumps({
                "questions": [
                    {
                        "question": "Tell me about yourself",
                        "category": "opener",
                        "likelihood": 99,
                        "suggested_answer": "I'm a professional with X years of experience...",
                        "why_it_works": ["Opens with relevant experience", "Quantifies achievements", "Connects to role"]
                    }
                ],
                "questions_to_ask": [
                    {"question": "What does success look like in this role?", "why_good": "Shows results-orientation"}
                ],
                "key_numbers": ["5 years experience", "40% efficiency increase", "$2M budget"],
                "key_achievements": ["Process improvement initiative", "Cross-functional leadership"]
            })
        elif "analyze" in prompt.lower() or "keyword" in prompt.lower():
            return json.dumps({
                "title": "Senior Analyst",
                "company": "Company Name",
                "keywords": {
                    "must_have": [{"keyword": "analysis", "count": 5}, {"keyword": "reporting", "count": 3}],
                    "important": ["Excel", "communication", "teamwork"],
                    "optional": ["Python", "SQL"]
                },
                "requirements": ["Bachelor's degree", "3+ years experience", "Strong analytical skills"],
                "responsibilities": ["Analyze data", "Prepare reports", "Present findings"]
            })
        else:
            return json.dumps({"response": "AI service mock response", "status": "demo_mode"})


# Singleton instance
ai_service = AIService()
