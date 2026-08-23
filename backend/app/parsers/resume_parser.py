"""
Structured Resume Parser.
Converts unstructured resume text into a validated CandidateProfile model.
Uses LLM structured extraction with heuristic fallbacks for high reliability.
"""
import re
from typing import Optional
from backend.app.schemas.resume import (
    CandidateProfile,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    CertificationItem,
)
from backend.app.llm.base import BaseLLMProvider
from backend.app.llm.factory import get_llm_provider
from backend.app.core.logging import logger

RESUME_PARSE_SYSTEM_PROMPT = """
You are an expert AI Resume Parser and HR data extraction system.
Extract structured candidate information from the provided resume text STRICTLY adhering to the schema.

RULES:
1. NEVER hallucinate, guess, or invent candidate information not explicitly stated in the resume.
2. If any piece of information (email, phone, location, summary, education, experience, etc.) is missing, return null or an empty list.
3. Normalize extracted skills into standard industry terms (e.g., "ReactJS" -> "React", "k8s" -> "Kubernetes").
4. Extract all explicit work experience with titles, company names, dates, responsibilities, and technologies used.
5. Extract degrees, majors, and institutions accurately.
6. DO NOT extract or infer protected characteristics (age, gender, race, religion, marital status, photograph, disability).
7. Return ONLY valid JSON matching the CandidateProfile schema.
"""


class ResumeParser:
    """Service to parse extracted resume text into validated CandidateProfile schemas."""

    def __init__(self, llm_provider: Optional[BaseLLMProvider] = None):
        self.llm = llm_provider or get_llm_provider()

    def parse(self, resume_text: str, filename: Optional[str] = None) -> CandidateProfile:
        """
        Parses raw resume text into a CandidateProfile.
        Includes error handling and heuristic fallback if LLM encounters issues.
        """
        if not resume_text or not resume_text.strip():
            logger.warning(f"Empty resume text provided for parsing ({filename}).")
            return CandidateProfile(
                name=filename.replace(".pdf", "") if filename else "Unknown Candidate",
                summary="Empty resume document provided.",
                raw_text="",
            )

        prompt = f"Resume Document Content:\n\n{resume_text}"

        try:
            profile = self.llm.generate_structured(
                prompt=prompt,
                response_model=CandidateProfile,
                system_prompt=RESUME_PARSE_SYSTEM_PROMPT,
            )
            # Ensure raw_text is populated
            if not profile.raw_text:
                profile.raw_text = resume_text

            # If name was not detected, use filename as fallback identifier
            if not profile.name or profile.name.strip() in ["", "Unknown", "Candidate"]:
                if filename:
                    clean_name = re.sub(r"[-_]", " ", filename.replace(".pdf", "")).title()
                    profile.name = clean_name
                else:
                    profile.name = "Candidate"

            logger.info(f"Successfully parsed candidate profile for '{profile.name}' ({len(profile.skills)} skills found).")
            return profile

        except Exception as e:
            logger.error(f"LLM structured parsing failed for '{filename}': {e}. Applying heuristic fallback.")
            return self._heuristic_fallback_parse(resume_text, filename)

    def _heuristic_fallback_parse(self, text: str, filename: Optional[str] = None) -> CandidateProfile:
        """Reliable regex-based fallback parser when LLM generation fails."""
        # 1. Email extraction
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
        email = email_match.group(0) if email_match else None

        # 2. Phone extraction
        phone_match = re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text)
        phone = phone_match.group(0) if phone_match else None

        # 3. Name heuristic
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        name = "Candidate"
        if filename:
            name = re.sub(r"[-_]", " ", filename.replace(".pdf", "")).title()
        elif lines:
            for l in lines[:3]:
                if "@" not in l and not any(c.isdigit() for c in l):
                    name = l
                    break

        # 4. Basic skills detection
        text_lower = text.lower()
        common_tech = [
            "Python", "FastAPI", "Django", "Flask", "React", "TypeScript", "JavaScript",
            "Node.js", "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker",
            "Kubernetes", "AWS", "GCP", "Git", "REST API", "GraphQL", "CI/CD", "Linux"
        ]
        matched_skills = [s for s in common_tech if re.search(rf"\b{re.escape(s.lower())}\b", text_lower)]

        return CandidateProfile(
            name=name,
            email=email,
            phone=phone,
            location="Identified in resume text",
            summary=lines[0] if lines else "Extracted candidate profile.",
            skills=matched_skills,
            education=[],
            experience=[],
            projects=[],
            certifications=[],
            raw_text=text,
        )


resume_parser = ResumeParser()
