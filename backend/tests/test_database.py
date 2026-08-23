"""
Unit tests for SQLAlchemy Database Models and CRUD operations.
"""
from backend.app.database.models import Candidate, Resume, ParsedResume, JobDescription, MatchResult


def test_database_candidate_crud(db_session):
    # Create
    candidate = Candidate(
        name="Test Candidate",
        email="test@candidate.com",
        phone="123-456-7890",
        location="New York, NY",
    )
    db_session.add(candidate)
    db_session.commit()
    db_session.refresh(candidate)

    assert candidate.id is not None
    assert candidate.name == "Test Candidate"

    # Query
    queried = db_session.query(Candidate).filter(Candidate.id == candidate.id).first()
    assert queried is not None
    assert queried.email == "test@candidate.com"

    # Resume relationship
    resume = Resume(
        candidate_id=candidate.id,
        filename="resume.pdf",
        extracted_text="Resume text content",
        page_count=1,
    )
    db_session.add(resume)
    db_session.commit()

    assert len(candidate.resumes) == 1
    assert candidate.resumes[0].filename == "resume.pdf"


def test_database_job_and_match_crud(db_session):
    candidate = Candidate(name="Match Candidate", email="match@candidate.com")
    db_session.add(candidate)
    db_session.commit()

    job = JobDescription(
        job_title="Software Architect",
        raw_text="Architect job description",
        structured_data={"job_title": "Software Architect", "required_skills": ["Python"]},
    )
    db_session.add(job)
    db_session.commit()

    match = MatchResult(
        candidate_id=candidate.id,
        job_id=job.id,
        baseline_score=85.0,
        semantic_score=90.0,
        final_score=88.5,
        recommendation="SHORTLIST",
        evaluation_data={"strengths": ["Architecture experience"]},
    )
    db_session.add(match)
    db_session.commit()

    assert match.id is not None
    assert len(job.match_results) == 1
    assert job.match_results[0].final_score == 88.5
