"""
Pytest configuration and shared fixtures for unit and integration testing.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.database.session import Base, get_db
from backend.app.schemas.resume import CandidateProfile, EducationItem, ExperienceItem
from backend.app.schemas.job import JobProfile


from sqlalchemy.pool import StaticPool

# In-memory SQLite engine with StaticPool to share connection across test threads
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Provides a fresh, isolated database session per test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Provides a FastAPI test client with mocked database dependency."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_candidate_profile():
    """Standard candidate profile fixture for matching tests."""
    return CandidateProfile(
        name="Alex Chen",
        email="alex.chen@example.com",
        phone="555-0199",
        location="San Francisco, CA",
        summary="Senior Backend Software Engineer with expertise in distributed systems.",
        skills=["Python", "FastAPI", "PostgreSQL", "Docker", "AWS", "Redis"],
        education=[
            EducationItem(
                institution="UC Berkeley",
                degree="B.S.",
                field_of_study="Computer Science",
                end_year="2019",
            )
        ],
        experience=[
            ExperienceItem(
                company="CloudTech",
                title="Senior Software Engineer",
                start_date="2021",
                end_date="Present",
                is_current=True,
                description="Built high-throughput backend APIs with FastAPI and PostgreSQL.",
                responsibilities=["Architected microservices", "Designed caching layer with Redis"],
                technologies=["Python", "FastAPI", "PostgreSQL", "Docker"],
            )
        ],
        projects=[],
        certifications=[],
        raw_text="Alex Chen. Python, FastAPI, PostgreSQL, Docker, AWS, Redis. 5 years experience.",
    )


@pytest.fixture
def sample_job_profile():
    """Standard job description profile fixture for matching tests."""
    return JobProfile(
        job_title="Senior Python Backend Engineer",
        department="Engineering",
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker"],
        preferred_skills=["Redis", "AWS", "Kubernetes"],
        education_requirements=["Bachelor's degree in Computer Science or related"],
        experience_requirements=["4+ years software development experience"],
        responsibilities=["Build backend microservices", "Optimize database systems"],
        raw_text="We are hiring a Senior Python Backend Engineer...",
    )
