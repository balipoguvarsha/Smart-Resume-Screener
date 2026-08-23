"""
Unit tests for LLM Semantic Matching Engine.
"""
from backend.app.matching.semantic_matcher import semantic_matcher
from backend.app.schemas.matching import SemanticEvaluation


def test_semantic_matcher_evaluation(sample_candidate_profile, sample_job_profile):
    eval_result = semantic_matcher.evaluate(sample_candidate_profile, sample_job_profile)

    assert isinstance(eval_result, SemanticEvaluation)
    assert 0.0 <= eval_result.overall_score <= 100.0
    assert 0.0 <= eval_result.skills_score <= 100.0
    assert 0.0 <= eval_result.experience_score <= 100.0
    assert eval_result.recommendation in ["SHORTLIST", "REVIEW", "REJECT"]
    assert len(eval_result.strengths) > 0
    assert len(eval_result.justification) > 10


def test_semantic_matcher_fallback():
    # Test that fallback works seamlessly when LLM provider is invoked
    from backend.app.schemas.resume import CandidateProfile
    from backend.app.schemas.job import JobProfile

    candidate = CandidateProfile(
        name="Test Person",
        skills=["Python", "FastAPI"],
        raw_text="Python developer with FastAPI experience.",
    )
    job = JobProfile(
        job_title="Python Dev",
        required_skills=["Python", "FastAPI"],
    )

    result = semantic_matcher._fallback_evaluation(candidate, job)
    assert isinstance(result, SemanticEvaluation)
    assert result.overall_score >= 70.0
    assert result.recommendation == "SHORTLIST"
