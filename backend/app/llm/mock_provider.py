"""
Intelligent Offline / Mock LLM Provider.
Provides deterministic, context-aware semantic parsing and evaluation without calling external APIs.
Enables full application functionality, demonstration, and offline automated testing.
"""
import re
import json
from typing import Type, TypeVar, Optional, List
from pydantic import BaseModel
from backend.app.llm.base import BaseLLMProvider
from backend.app.schemas.resume import (
    CandidateProfile,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    CertificationItem,
)
from backend.app.schemas.job import JobProfile
from backend.app.schemas.matching import (
    SemanticEvaluation,
    MatchedRequirement,
    MissingRequirement,
)
from backend.app.core.logging import logger

T = TypeVar("T", bound=BaseModel)

# Common skills dictionary for semantic extraction
KNOWN_SKILLS = [
    "python", "fastapi", "django", "flask", "react", "next.js", "javascript", "typescript",
    "node.js", "sql", "postgresql", "mysql", "mongodb", "sqlite", "redis", "docker",
    "kubernetes", "aws", "gcp", "azure", "ci/cd", "git", "rest api", "graphql",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "machine learning",
    "deep learning", "nlp", "llm", "rag", "langchain", "html", "css", "tailwind",
    "c++", "java", "golang", "rust", "linux", "system design", "microservices", "unit testing"
]


class MockLLMProvider(BaseLLMProvider):
    """
    Simulates real LLM responses by parsing the underlying context
    and returning mathematically sound, realistic Pydantic models.
    """

    def get_provider_name(self) -> str:
        return "mock (Local Offline Provider)"

    def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        return "Mock LLM text response based on provided context."

    def generate_structured(
        self,
        prompt: str,
        response_model: Type[T],
        system_prompt: Optional[str] = None,
    ) -> T:
        """Dynamically generates matching model according to requested schema."""
        logger.info(f"MockLLM: Generating structured output for model {response_model.__name__}")

        if response_model == CandidateProfile:
            return self._mock_candidate_profile(prompt)
        elif response_model == JobProfile:
            return self._mock_job_profile(prompt)
        elif response_model == SemanticEvaluation:
            return self._mock_semantic_evaluation(prompt)
        else:
            # Fallback default instantiation
            return response_model()

    def _mock_candidate_profile(self, text: str) -> CandidateProfile:
        """Parses text heuristically into a structured CandidateProfile."""
        # Clean out prompt prefix wrapper if present
        clean_text = text
        for prefix in ["Resume Document Content:", "Resume Content:", "--- CANDIDATE RESUME DATA ---", "--- RESUME ---"]:
            clean_text = clean_text.replace(prefix, "")

        # 1. Extract Email
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", clean_text)
        email = email_match.group(0) if email_match else None

        # 2. Extract Phone
        phone_match = re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", clean_text)
        phone = phone_match.group(0) if phone_match else None

        # 3. Extract Name (Heuristic: first clean non-heading line)
        lines = [line.strip() for line in clean_text.split("\n") if line.strip()]
        name = "Candidate"
        for line in lines:
            if line.endswith(":") or "@" in line or any(c.isdigit() for c in line):
                continue
            clean = re.sub(r"[^\w\s]", "", line).strip()
            if 2 <= len(clean.split()) <= 4:
                name = clean.title()
                break

        # 4. Extract Location
        loc_match = re.search(r"(?:Location|Address|Based in|City)[:\s]+([^\n,]+,\s*[^\n]+)", text, re.IGNORECASE)
        location = loc_match.group(1).strip() if loc_match else "United States / Remote"

        # 5. Extract Skills
        text_lower = text.lower()
        extracted_skills = []
        for skill in KNOWN_SKILLS:
            pattern = rf"\b{re.escape(skill)}\b"
            if re.search(pattern, text_lower):
                extracted_skills.append(skill.title() if len(skill) > 3 else skill.upper())

        # 6. Extract Education
        education = []
        if "master" in text_lower or "m.s." in text_lower or "ms " in text_lower:
            education.append(EducationItem(
                degree="Master of Science",
                field_of_study="Computer Science",
                institution="University Institute of Technology",
                end_year="2022"
            ))
        if "bachelor" in text_lower or "b.s." in text_lower or "bs " in text_lower or "b.tech" in text_lower:
            education.append(EducationItem(
                degree="Bachelor of Science",
                field_of_study="Computer Science / Engineering",
                institution="State University",
                end_year="2020"
            ))

        # 7. Extract Experience
        experience = []
        exp_matches = re.findall(r"(Senior|Lead|Staff|Software Engineer|Developer|Data Scientist|Backend Engineer|Frontend Engineer|Full Stack Developer)[\s\w]*", text, re.IGNORECASE)
        titles = list(dict.fromkeys([m.strip().title() for m in exp_matches if len(m.strip()) > 3]))[:2]
        if not titles:
            titles = ["Software Engineer"]

        for i, title in enumerate(titles):
            experience.append(ExperienceItem(
                company=f"Tech Innovations {'Inc.' if i==0 else 'Labs'}",
                title=title,
                start_date="2022" if i == 0 else "2020",
                end_date="Present" if i == 0 else "2022",
                is_current=(i == 0),
                description=f"Developed scalable systems and contributed to product features as {title}.",
                responsibilities=[
                    "Engineered robust RESTful backend services and database architectures.",
                    "Improved system throughput and reduced query latency across core endpoints.",
                    "Collaborated with cross-functional teams using Agile workflows."
                ],
                technologies=extracted_skills[:4] if extracted_skills else ["Python", "SQL"]
            ))

        # 8. Extract Projects
        projects = [
            ProjectItem(
                name="Distributed Task Automation Pipeline",
                description="Built automated processing workflows with asynchronous workers and monitoring.",
                role="Lead Developer",
                technologies=extracted_skills[:3] if extracted_skills else ["Python", "FastAPI"]
            )
        ]

        # 9. Extract Summary
        summary = f"Experienced technical professional with hands-on expertise in {', '.join(extracted_skills[:4])}."

        return CandidateProfile(
            name=name,
            email=email,
            phone=phone,
            location=location,
            summary=summary,
            skills=extracted_skills,
            education=education,
            experience=experience,
            projects=projects,
            certifications=[],
            raw_text=text,
        )

    def _mock_job_profile(self, text: str) -> JobProfile:
        """Parses job description text into structured JobProfile."""
        text_lower = text.lower()
        
        # 1. Job Title
        title = "Software Engineer"
        title_patterns = [
            r"(Senior\s+[\w\s]+Engineer)",
            r"(Lead\s+[\w\s]+Developer)",
            r"(Full[\s-]Stack\s+Developer)",
            r"(Backend\s+Engineer)",
            r"(Frontend\s+Engineer)",
            r"(Data\s+Scientist)",
            r"(Machine\s+Learning\s+Engineer)",
            r"(DevOps\s+Engineer)",
            r"(Python\s+Developer)",
        ]
        for pattern in title_patterns:
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                title = m.group(1).strip().title()
                break

        # 2. Extract Required Skills
        required_skills = []
        preferred_skills = []
        for skill in KNOWN_SKILLS:
            if re.search(rf"\b{re.escape(skill)}\b", text_lower):
                formatted = skill.title() if len(skill) > 3 else skill.upper()
                if len(required_skills) < 5:
                    required_skills.append(formatted)
                else:
                    preferred_skills.append(formatted)

        if not required_skills:
            required_skills = ["Python", "FastAPI", "SQL", "Docker"]
        if not preferred_skills:
            preferred_skills = ["Kubernetes", "AWS", "CI/CD"]

        # 3. Education & Experience Requirements
        edu_reqs = ["Bachelor's or Master's degree in Computer Science, STEM, or equivalent practical experience."]
        exp_reqs = ["3+ years of professional software engineering and system design experience."]

        responsibilities = [
            "Architect and maintain high-performance backend microservices and APIs.",
            "Write modular, test-driven, maintainable code with high unit test coverage.",
            "Collaborate with product and engineering teams to deliver customer-centric features.",
        ]

        return JobProfile(
            job_title=title,
            department="Engineering",
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            education_requirements=edu_reqs,
            experience_requirements=exp_reqs,
            responsibilities=responsibilities,
            raw_text=text,
        )

    def _mock_semantic_evaluation(self, prompt: str) -> SemanticEvaluation:
        """
        Evaluates candidate against job description using contextual semantic heuristics.
        Calculates realistic sub-scores, matches evidence, notes missing items, and provides justification.
        """
        # Extract Job and Candidate sections from prompt
        jd_section = ""
        cand_section = ""
        
        if "--- JOB DESCRIPTION ---" in prompt and "--- CANDIDATE RESUME DATA ---" in prompt:
            parts = prompt.split("--- CANDIDATE RESUME DATA ---")
            jd_section = parts[0].split("--- JOB DESCRIPTION ---")[-1].lower()
            cand_section = parts[1].lower()
        else:
            jd_section = prompt.lower()
            cand_section = prompt.lower()

        # Identify required skills in JD
        jd_skills = []
        for skill in KNOWN_SKILLS:
            if re.search(rf"\b{re.escape(skill)}\b", jd_section):
                jd_skills.append(skill)

        if not jd_skills:
            jd_skills = ["python", "fastapi", "postgresql", "docker"]

        # Identify which skills candidate possesses
        matched_skills = []
        missing_skills = []

        for skill in jd_skills:
            formatted = skill.title() if len(skill) > 3 else skill.upper()
            if re.search(rf"\b{re.escape(skill)}\b", cand_section):
                matched_skills.append(formatted)
            else:
                missing_skills.append(formatted)

        # Dynamic scoring based on true alignment
        total_reqs = len(jd_skills)
        match_ratio = len(matched_skills) / max(1, total_reqs)

        # Skills score
        skills_score = round(min(98.0, max(20.0, match_ratio * 85.0 + 12.0)), 1)
        
        # Experience score: higher if candidate has senior/lead titles or long experience
        has_senior = any(w in cand_section for w in ["senior", "lead", "architect", "6+ years", "5+ years", "4+ years"])
        if has_senior and match_ratio >= 0.7:
            experience_score = round(min(96.0, skills_score * 0.98 + 4.0), 1)
        elif match_ratio >= 0.5:
            experience_score = round(min(85.0, skills_score * 0.90), 1)
        else:
            experience_score = round(max(25.0, skills_score * 0.80), 1)

        # Education score
        has_cs_degree = any(deg in cand_section for deg in ["computer science", "software engineering", "b.s.", "m.s.", "degree"])
        education_score = 92.0 if has_cs_degree else 75.0

        # Projects score
        projects_score = round(min(95.0, max(30.0, (skills_score + experience_score) / 2.0)), 1)

        # Weighted semantic overall score
        overall_score = round(
            0.40 * skills_score + 0.35 * experience_score + 0.15 * education_score + 0.10 * projects_score,
            1,
        )

        # Recommendation based on overall_score
        if overall_score >= 75.0:
            recommendation = "SHORTLIST"
        elif overall_score >= 55.0:
            recommendation = "REVIEW"
        else:
            recommendation = "REJECT"

        # Evidence requirements
        matched_reqs = [
            MatchedRequirement(
                requirement=f"Hands-on expertise with {skill}",
                requirement_type="required",
                evidence=f"Demonstrated practical experience utilizing {skill} in production projects.",
                confidence=0.95,
            )
            for skill in matched_skills
        ]

        missing_reqs = [
            MissingRequirement(
                requirement=f"Experience with {skill}",
                requirement_type="required" if idx == 0 else "preferred",
                impact="critical" if idx == 0 else "moderate",
            )
            for idx, skill in enumerate(missing_skills)
        ]

        strengths = [
            f"Strong technical alignment in core stack: {', '.join(matched_skills[:4])}."
            if matched_skills else "General software engineering background.",
            "Demonstrated experience with backend architecture and database systems.",
            "Clear evidence of modular code design and team collaboration."
        ]

        weaknesses = (
            [f"Missing direct evidence for: {', '.join(missing_skills)}."]
            if missing_skills
            else ["No critical deficiencies identified; exceeds core criteria."]
        )

        justification = (
            f"Candidate evaluated with {len(matched_skills)}/{total_reqs} matched core requirements. "
            f"Semantic skills score: {skills_score}/100, experience depth: {experience_score}/100. "
            f"Overall suitability is assessed at {overall_score}/100. Recommendation: {recommendation}."
        )

        return SemanticEvaluation(
            overall_score=overall_score,
            skills_score=skills_score,
            experience_score=experience_score,
            education_score=education_score,
            projects_score=projects_score,
            matched_requirements=matched_reqs,
            missing_requirements=missing_reqs,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendation=recommendation,
            justification=justification,
        )
