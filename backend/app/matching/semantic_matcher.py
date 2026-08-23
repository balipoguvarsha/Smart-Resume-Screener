"""
LLM Semantic Matching Engine.
Evaluates contextual alignment between candidate profiles and job requirements.
Focuses on technical depth, transferrable skills, and evidence without relying on exact keywords.
"""
import json
from typing import Optional
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile
from backend.app.schemas.matching import (
    SemanticEvaluation,
    MatchedRequirement,
    MissingRequirement,
)
from backend.app.llm.base import BaseLLMProvider
from backend.app.llm.factory import get_llm_provider
from backend.app.core.logging import logger

SEMANTIC_MATCH_SYSTEM_PROMPT = """
You are an expert, objective Senior Technical Hiring Auditor.
Your task is to conduct an unbiased, deep semantic evaluation of a candidate's resume against a job description.

MANDATORY ETHICAL & COMPLIANCE RULES:
1. FAIRNESS & ANTI-BIAS: Do NOT consider, evaluate, or penalize based on candidate name, gender, age, ethnicity, nationality, religion, caste, gaps unrelated to qualifications, or photo. Base your evaluation 100% on job-relevant skills, experience, and evidence.
2. NO HALLUCINATIONS: NEVER invent experience, skills, or projects not present in the candidate resume.
3. CONTEXTUAL & SEMANTIC UNDERSTANDING: Look for true domain competence, not just exact keyword matches (e.g. PostgreSQL/MySQL = Relational DBs; PyTorch/TensorFlow = Deep Learning).
4. EVIDENCE CITATIONS: Whenever marking a requirement as satisfied, cite clear evidence or quote from the candidate resume.
5. EXPLICIT DISTINCTION: Distinguish must-have required skills from nice-to-have preferred skills.
6. SCORING SCALE (0 - 100):
   - 90-100: Exceptional fit; exceeds all requirements with strong demonstrated evidence.
   - 75-89: Strong fit (SHORTLIST); satisfies all required skills with relevant experience.
   - 55-74: Moderate fit (REVIEW); satisfies most requirements but has some gaps or junior experience.
   - 0-54: Poor fit (REJECT); missing fundamental core requirements.
7. Return ONLY valid JSON strictly matching the SemanticEvaluation schema.
"""


class SemanticMatcher:
    """Service to execute semantic matching via LLM with robust error fallback."""

    def __init__(self, llm_provider: Optional[BaseLLMProvider] = None):
        self.llm = llm_provider or get_llm_provider()

    def evaluate(self, candidate: CandidateProfile, job: JobProfile) -> SemanticEvaluation:
        """
        Conducts semantic matching between a candidate and a job description.
        """
        # Format structured candidate data for prompt
        candidate_summary = {
            "skills": candidate.skills,
            "experience": [
                {
                    "title": exp.title,
                    "company": exp.company,
                    "duration": f"{exp.start_date} to {exp.end_date}",
                    "responsibilities": exp.responsibilities,
                    "technologies": exp.technologies,
                }
                for exp in candidate.experience
            ],
            "education": [
                {
                    "degree": edu.degree,
                    "field": edu.field_of_study,
                    "institution": edu.institution,
                    "year": edu.end_year,
                }
                for edu in candidate.education
            ],
            "projects": [
                {
                    "name": p.name,
                    "description": p.description,
                    "technologies": p.technologies,
                }
                for p in candidate.projects
            ],
            "raw_text_snippet": (candidate.raw_text or "")[:1500],
        }

        job_summary = {
            "job_title": job.job_title,
            "required_skills": job.required_skills,
            "preferred_skills": job.preferred_skills,
            "experience_requirements": job.experience_requirements,
            "education_requirements": job.education_requirements,
            "responsibilities": job.responsibilities,
        }

        prompt = (
            f"EVALUATE THIS CANDIDATE AGAINST THE TARGET JOB POSTING.\n\n"
            f"--- JOB DESCRIPTION ---\n{json.dumps(job_summary, indent=2)}\n\n"
            f"--- CANDIDATE RESUME DATA ---\n{json.dumps(candidate_summary, indent=2)}\n\n"
            f"Perform comprehensive semantic evaluation and return JSON conforming to the SemanticEvaluation schema."
        )

        try:
            evaluation = self.llm.generate_structured(
                prompt=prompt,
                response_model=SemanticEvaluation,
                system_prompt=SEMANTIC_MATCH_SYSTEM_PROMPT,
            )
            logger.info(
                f"Semantic evaluation complete for candidate '{candidate.name}' - "
                f"Score: {evaluation.overall_score}, Recommendation: {evaluation.recommendation}"
            )
            return evaluation

        except Exception as e:
            logger.error(f"Semantic LLM evaluation failed: {e}. Generating fallback semantic evaluation.")
            return self._fallback_evaluation(candidate, job)

    def _fallback_evaluation(self, candidate: CandidateProfile, job: JobProfile) -> SemanticEvaluation:
        """Heuristic fallback evaluation ensuring system resilience."""
        cand_skills_lower = [s.lower() for s in candidate.skills]
        matched_reqs = []
        missing_reqs = []

        for req in job.required_skills:
            if any(req.lower() in s or s in req.lower() for s in cand_skills_lower):
                matched_reqs.append(
                    MatchedRequirement(
                        requirement=req,
                        requirement_type="required",
                        evidence=f"Candidate lists expertise in {req}.",
                        confidence=0.85,
                    )
                )
            else:
                missing_reqs.append(
                    MissingRequirement(
                        requirement=req,
                        requirement_type="required",
                        impact="moderate",
                    )
                )

        skills_count = len(job.required_skills) or 1
        score_ratio = len(matched_reqs) / skills_count
        score = round(max(40.0, min(95.0, score_ratio * 80.0 + 15.0)), 1)

        recommendation = "SHORTLIST" if score >= 75.0 else ("REVIEW" if score >= 55.0 else "REJECT")

        return SemanticEvaluation(
            overall_score=score,
            skills_score=score,
            experience_score=score * 0.9,
            education_score=85.0,
            projects_score=score * 0.85,
            matched_requirements=matched_reqs,
            missing_requirements=missing_reqs,
            strengths=[f"Demonstrated background in {len(matched_reqs)} core required technologies."],
            weaknesses=[f"Missing direct evidence for: {', '.join([m.requirement for m in missing_reqs[:2]])}"] if missing_reqs else [],
            recommendation=recommendation,
            justification=f"Fallback semantic evaluation: matched {len(matched_reqs)}/{skills_count} required skills. Recommendation: {recommendation}.",
        )


semantic_matcher = SemanticMatcher()
