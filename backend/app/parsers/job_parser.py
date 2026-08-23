"""
Job Description Processing Service.
Converts unstructured job descriptions into structured JobProfile models,
clearly separating required skills, preferred qualifications, and core responsibilities.
"""
import re
from typing import Optional
from backend.app.schemas.job import JobProfile
from backend.app.llm.base import BaseLLMProvider
from backend.app.llm.factory import get_llm_provider
from backend.app.core.logging import logger

JOB_PARSE_SYSTEM_PROMPT = """
You are an expert Job Description Analyzer and Talent Acquisition Specialist.
Parse the provided job posting text into a structured JobProfile JSON format.

RULES:
1. Extract the primary 'job_title'. If not explicitly mentioned, synthesize the most accurate industry title.
2. Clearly distinguish MUST-HAVE/REQUIRED skills from NICE-TO-HAVE/PREFERRED skills.
   - Required skills: Technologies or qualifications explicitly noted as required, mandatory, or essential.
   - Preferred skills: Items marked as bonus, plus, preferred, or nice-to-have.
3. Extract education requirements (e.g. BS in CS or equivalent experience).
4. Extract experience requirements (e.g. 3+ years in Python backend development).
5. Extract key job responsibilities as distinct action-oriented items.
6. Return ONLY valid JSON matching the JobProfile schema.
"""


class JobParser:
    """Service to parse raw job description text into structured JobProfile schemas."""

    def __init__(self, llm_provider: Optional[BaseLLMProvider] = None):
        self.llm = llm_provider or get_llm_provider()

    def parse(self, raw_text: str, default_title: Optional[str] = None) -> JobProfile:
        """
        Parses raw job text into structured JobProfile.
        Falls back to rule-based parsing if LLM is unavailable or fails.
        """
        if not raw_text or not raw_text.strip():
            return JobProfile(
                job_title=default_title or "Software Engineer",
                required_skills=["Software Development"],
                preferred_skills=[],
                education_requirements=[],
                experience_requirements=[],
                responsibilities=[],
                raw_text="",
            )

        prompt = f"Job Description Text:\n\n{raw_text}"

        try:
            profile = self.llm.generate_structured(
                prompt=prompt,
                response_model=JobProfile,
                system_prompt=JOB_PARSE_SYSTEM_PROMPT,
            )
            if not profile.raw_text:
                profile.raw_text = raw_text

            if default_title and (not profile.job_title or profile.job_title == "Software Engineer"):
                profile.job_title = default_title

            logger.info(
                f"Successfully parsed JobProfile: '{profile.job_title}' "
                f"({len(profile.required_skills)} required, {len(profile.preferred_skills)} preferred skills)."
            )
            return profile

        except Exception as e:
            logger.error(f"Job parser LLM call failed: {e}. Using fallback heuristic extraction.")
            return self._heuristic_fallback_parse(raw_text, default_title)

    def _heuristic_fallback_parse(self, text: str, default_title: Optional[str] = None) -> JobProfile:
        """Rule-based fallback parser for job postings."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        
        # 1. Determine title
        title = default_title or (lines[0] if lines and len(lines[0]) < 60 else "Software Engineer")

        # 2. Extract skills
        text_lower = text.lower()
        skills_catalog = [
            "Python", "FastAPI", "Django", "Flask", "React", "TypeScript", "JavaScript",
            "Node.js", "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker",
            "Kubernetes", "AWS", "GCP", "Git", "REST API", "GraphQL", "CI/CD", "Linux",
            "PyTorch", "TensorFlow", "Pandas", "Scikit-Learn", "Machine Learning"
        ]
        
        found = [s for s in skills_catalog if re.search(rf"\b{re.escape(s.lower())}\b", text_lower)]
        required = found[:5] if found else ["Software Engineering", "Python"]
        preferred = found[5:8] if len(found) > 5 else []

        return JobProfile(
            job_title=title,
            department="Engineering",
            required_skills=required,
            preferred_skills=preferred,
            education_requirements=["Bachelor's degree in STEM or equivalent practical experience"],
            experience_requirements=["2+ years relevant technical experience"],
            responsibilities=lines[1:4] if len(lines) > 3 else ["Design and build scalable software solutions"],
            raw_text=text,
        )


job_parser = JobParser()
