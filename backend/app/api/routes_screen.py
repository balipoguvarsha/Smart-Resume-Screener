"""
Core Screening and Ranking API route.
"""
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database.session import get_db
from backend.app.services.screening_service import screening_service
from backend.app.schemas.matching import ScreeningResponse
from backend.app.core.logging import logger

router = APIRouter(prefix="/screen", tags=["Screening"])


@router.post(
    "",
    response_model=ScreeningResponse,
    summary="Screen multiple resume PDFs against a job description",
)
async def screen_candidates(
    files: List[UploadFile] = File(..., description="List of resume PDF files"),
    job_text: str = Form(..., min_length=10, description="Job description text"),
    job_title: Optional[str] = Form(None, description="Optional job title override"),
    db: Session = Depends(get_db),
):
    """
    Main screening pipeline endpoint:
    1. Extracts text from each PDF resume.
    2. Parses candidates into structured profiles.
    3. Analyzes job description requirements.
    4. Computes deterministic baseline match scores.
    5. Performs semantic LLM matching and evidence extraction.
    6. Combines scores, calculates recommendations (SHORTLIST/REVIEW/REJECT).
    7. Persists everything to the database.
    8. Ranks and returns candidates with detailed reasoning.
    """
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one resume PDF file must be uploaded.",
        )

    # Read file bytes
    files_data = []
    for f in files:
        if not f.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File '{f.filename}' is not a PDF. Only PDF resumes are supported.",
            )
        content = await f.read()
        files_data.append((f.filename, content))

    try:
        response = screening_service.screen_resumes(
            db=db,
            files_data=files_data,
            job_text=job_text,
            job_title_hint=job_title,
        )
        return response
    except Exception as e:
        logger.error(f"Screening workflow failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Screening execution failed: {str(e)}",
        )
