"""
Job Description processing and management API routes.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database.session import get_db
from backend.app.database.models import JobDescription
from backend.app.parsers.job_parser import job_parser
from backend.app.schemas.job import JobProfile, JobCreateRequest, JobResponse
from backend.app.core.logging import logger

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post(
    "/parse",
    response_model=JobProfile,
    summary="Parse raw job description into structured requirements",
)
def parse_job_description(request: JobCreateRequest):
    """Converts raw job text into structured required/preferred skills and criteria."""
    try:
        profile = job_parser.parse(request.raw_text, default_title=request.job_title)
        return profile
    except Exception as e:
        logger.error(f"Job parsing failure: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse job description: {str(e)}",
        )


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create and store a structured job description",
)
def create_job(request: JobCreateRequest, db: Session = Depends(get_db)):
    """Parses and persists a job description to the database."""
    profile = job_parser.parse(request.raw_text, default_title=request.job_title)
    
    db_job = JobDescription(
        job_title=profile.job_title,
        raw_text=request.raw_text,
        structured_data=profile.model_dump(),
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


@router.get(
    "",
    response_model=List[JobResponse],
    summary="List all stored job descriptions",
)
def list_jobs(db: Session = Depends(get_db), skip: int = 0, limit: int = 50):
    """Retrieve saved job postings."""
    jobs = db.query(JobDescription).order_by(JobDescription.created_at.desc()).offset(skip).limit(limit).all()
    return jobs


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    summary="Get a job description by ID",
)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve a single job posting by ID."""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job description not found")
    return job
