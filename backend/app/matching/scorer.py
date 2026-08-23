"""
Scoring Engine.
Computes the weighted composite final score combining deterministic baseline and LLM semantic scores.
"""
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile
from backend.app.schemas.matching import (
    BaselineEvaluation,
    SemanticEvaluation,
    FinalMatchResult,
)
from backend.app.core.config import get_settings
from backend.app.core.logging import logger


class Scorer:
    """Calculates weighted combined scores and applies recommendation thresholds."""

    def __init__(self):
        self.settings = get_settings()

    def calculate_final_score(
        self,
        baseline_eval: BaselineEvaluation,
        semantic_eval: SemanticEvaluation,
        candidate_profile: CandidateProfile,
        job_profile: JobProfile,
        candidate_id: int = None,
        job_id: int = None,
    ) -> FinalMatchResult:
        """
        Combines baseline score and semantic score with configured weights.
        """
        b_weight = self.settings.BASELINE_WEIGHT
        s_weight = self.settings.SEMANTIC_WEIGHT

        # Calculate final score: (0.30 * baseline) + (0.70 * semantic)
        raw_final = (b_weight * baseline_eval.baseline_score) + (s_weight * semantic_eval.overall_score)
        final_score = round(max(0.0, min(100.0, raw_final)), 1)

        # Determine threshold-based recommendation
        if final_score >= self.settings.SHORTLIST_THRESHOLD:
            recommendation = "SHORTLIST"
        elif final_score >= self.settings.REVIEW_THRESHOLD:
            recommendation = "REVIEW"
        else:
            recommendation = "REJECT"

        logger.info(
            f"Candidate '{candidate_profile.name}' -> Baseline: {baseline_eval.baseline_score}, "
            f"Semantic: {semantic_eval.overall_score}, Final: {final_score} [{recommendation}]"
        )

        return FinalMatchResult(
            candidate_id=candidate_id,
            candidate_name=candidate_profile.name or "Unknown Candidate",
            candidate_email=candidate_profile.email,
            candidate_phone=candidate_profile.phone,
            candidate_location=candidate_profile.location,
            job_id=job_id,
            job_title=job_profile.job_title,
            baseline_score=baseline_eval.baseline_score,
            semantic_score=semantic_eval.overall_score,
            final_score=final_score,
            recommendation=recommendation,
            rank=None,  # Assigned by Ranker
            baseline_evaluation=baseline_eval,
            semantic_evaluation=semantic_eval,
            candidate_profile=candidate_profile,
            raw_resume_text=candidate_profile.raw_text,
        )


scorer = Scorer()
