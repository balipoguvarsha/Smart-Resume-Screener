"""
Unit tests for Scorer and Ranker modules.
"""
from backend.app.matching.scorer import scorer
from backend.app.matching.ranker import candidate_ranker
from backend.app.schemas.matching import (
    BaselineEvaluation,
    SemanticEvaluation,
    FinalMatchResult,
)


def test_scorer_composite_calculation(sample_candidate_profile, sample_job_profile):
    baseline = BaselineEvaluation(
        baseline_score=80.0,
        required_skills_match_pct=80.0,
        preferred_skills_match_pct=50.0,
        experience_years_matched=True,
        education_level_matched=True,
        matched_skills=["Python", "FastAPI"],
        missing_skills=["Docker"],
        explanation="Baseline calc",
    )
    semantic = SemanticEvaluation(
        overall_score=90.0,
        skills_score=92.0,
        experience_score=88.0,
        education_score=90.0,
        projects_score=85.0,
        matched_requirements=[],
        missing_requirements=[],
        strengths=["Great experience"],
        weaknesses=[],
        recommendation="SHORTLIST",
        justification="Strong fit",
    )

    result = scorer.calculate_final_score(
        baseline_eval=baseline,
        semantic_eval=semantic,
        candidate_profile=sample_candidate_profile,
        job_profile=sample_job_profile,
    )

    # Expected: (0.30 * 80.0) + (0.70 * 90.0) = 24.0 + 63.0 = 87.0
    assert result.final_score == 87.0
    assert result.recommendation == "SHORTLIST"
    assert result.candidate_name == "Alex Chen"


def test_candidate_ranker_ordering():
    c1 = FinalMatchResult(
        candidate_name="Alice",
        baseline_score=80.0,
        semantic_score=85.0,
        final_score=83.5,
        recommendation="SHORTLIST",
        baseline_evaluation=BaselineEvaluation(baseline_score=80.0, explanation=""),
        semantic_evaluation=SemanticEvaluation(overall_score=85.0, skills_score=85.0, experience_score=85.0, education_score=85.0, projects_score=85.0, recommendation="SHORTLIST", justification=""),
    )
    c2 = FinalMatchResult(
        candidate_name="Bob",
        baseline_score=90.0,
        semantic_score=95.0,
        final_score=93.5,
        recommendation="SHORTLIST",
        baseline_evaluation=BaselineEvaluation(baseline_score=90.0, explanation=""),
        semantic_evaluation=SemanticEvaluation(overall_score=95.0, skills_score=95.0, experience_score=95.0, education_score=95.0, projects_score=95.0, recommendation="SHORTLIST", justification=""),
    )
    c3 = FinalMatchResult(
        candidate_name="Charlie",
        baseline_score=50.0,
        semantic_score=50.0,
        final_score=50.0,
        recommendation="REJECT",
        baseline_evaluation=BaselineEvaluation(baseline_score=50.0, explanation=""),
        semantic_evaluation=SemanticEvaluation(overall_score=50.0, skills_score=50.0, experience_score=50.0, education_score=50.0, projects_score=50.0, recommendation="REJECT", justification=""),
    )

    ranked = candidate_ranker.rank_candidates([c1, c3, c2])

    assert len(ranked) == 3
    assert ranked[0].candidate_name == "Bob"
    assert ranked[0].rank == 1
    assert ranked[1].candidate_name == "Alice"
    assert ranked[1].rank == 2
    assert ranked[2].candidate_name == "Charlie"
    assert ranked[2].rank == 3
