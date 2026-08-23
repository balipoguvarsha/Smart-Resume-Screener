"""
Unit tests for structured resume and job description parsers.
"""
from backend.app.parsers.resume_parser import resume_parser
from backend.app.parsers.job_parser import job_parser
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile


def test_resume_parser_structured_extraction():
    raw_text = """
    Jane Developer
    Email: jane.dev@example.com | Phone: 555-987-6543 | Location: Seattle, WA
    
    Professional Summary:
    Experienced Software Engineer specializing in Python, FastAPI, and PostgreSQL.
    
    Skills:
    Python, FastAPI, Docker, PostgreSQL, Redis, Kubernetes
    
    Experience:
    Backend Engineer at TechCorp (2021 - Present)
    - Developed microservices in Python and FastAPI.
    - Optimized PostgreSQL queries.
    
    Education:
    Bachelor of Science in Computer Science, State University, 2020
    """

    profile = resume_parser.parse(raw_text, filename="jane_developer_resume.pdf")

    assert isinstance(profile, CandidateProfile)
    assert profile.name in ["Jane Developer", "Jane_developer_resume"]
    assert profile.email == "jane.dev@example.com"
    assert "Python" in [s.title() for s in profile.skills] or any("python" in s.lower() for s in profile.skills)
    assert len(profile.skills) > 0


def test_resume_parser_empty_text():
    profile = resume_parser.parse("", filename="empty_resume.pdf")
    assert isinstance(profile, CandidateProfile)
    assert profile.raw_text == ""
    assert profile.skills == []


def test_job_parser_structured_extraction():
    raw_jd = """
    Job Title: Senior Python Engineer
    Department: Platform
    
    We are seeking a Senior Python Engineer.
    
    Required Qualifications:
    - 5+ years experience in Python
    - Hands-on expertise with FastAPI or Django
    - PostgreSQL database design
    
    Preferred Qualifications:
    - Docker and Kubernetes
    - Redis caching
    
    Responsibilities:
    - Build scalable APIs
    - Maintain database pipelines
    """

    job = job_parser.parse(raw_jd, default_title="Senior Python Engineer")

    assert isinstance(job, JobProfile)
    assert "Python" in job.job_title or "Engineer" in job.job_title
    assert len(job.required_skills) > 0
    assert len(job.responsibilities) > 0
