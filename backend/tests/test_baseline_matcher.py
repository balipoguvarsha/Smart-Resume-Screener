"""
Unit tests for deterministic Baseline Matching Engine.
"""
from backend.app.matching.baseline_matcher import baseline_matcher, SKILL_ALIASES
from backend.app.schemas.resume import CandidateProfile, ExperienceItem, EducationItem
from backend.app.schemas.job import JobProfile


def test_baseline_matcher_exact_and_alias_matching(sample_candidate_profile, sample_job_profile):
    evaluation = baseline_matcher.evaluate(sample_candidate_profile, sample_job_profile)

    assert 0.0 <= evaluation.baseline_score <= 100.0
    assert evaluation.required_skills_match_pct >= 75.0
    assert "Python" in evaluation.matched_skills or "python" in [s.lower() for s in evaluation.matched_skills]
    assert "FastAPI" in evaluation.matched_skills or "fastapi" in [s.lower() for s in evaluation.matched_skills]
    assert evaluation.experience_years_matched is True
    assert evaluation.education_level_matched is True
    assert "Deterministic Baseline" in evaluation.explanation


def test_baseline_matcher_alias_resolution():
    candidate = CandidateProfile(
        name="Alias Test Candidate",
        skills=["k8s", "postgres", "py", "js", "drf"],
        raw_text="Experienced with k8s clusters and postgres db.",
    )
    job = JobProfile(
        job_title="DevOps / Backend",
        required_skills=["Kubernetes", "PostgreSQL", "Python"],
        preferred_skills=["JavaScript", "Django"],
    )

    evaluation = baseline_matcher.evaluate(candidate, job)

    assert evaluation.required_skills_match_pct == 100.0
    assert "Kubernetes" in evaluation.matched_skills
    assert "PostgreSQL" in evaluation.matched_skills
    assert "Python" in evaluation.matched_skills


def test_baseline_matcher_poor_fit():
    candidate = CandidateProfile(
        name="Graphic Designer",
        skills=["Photoshop", "Illustrator", "Figma", "UI Design"],
        raw_text="Expert graphic designer with Figma skills.",
    )
    job = JobProfile(
        job_title="C++ Systems Engineer",
        required_skills=["C++", "Linux", "Kernel", "GDB"],
        preferred_skills=["Assembly", "Rust"],
    )

    evaluation = baseline_matcher.evaluate(candidate, job)
    assert evaluation.required_skills_match_pct == 0.0
    assert evaluation.baseline_score < 30.0
    assert len(evaluation.missing_skills) >= 4
