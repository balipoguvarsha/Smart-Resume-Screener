"""
Candidate management and result detail API routes.
"""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.database.session import get_db
from backend.app.services.candidate_service import candidate_service

router = APIRouter(tags=["Candidates & Results"])


@router.get(
    "/candidates",
    summary="List all stored candidates",
)
def list_candidates(db: Session = Depends(get_db), skip: int = 0, limit: int = 100):
    """Retrieve list of candidate profiles with latest match scores."""
    return candidate_service.get_all_candidates(db, skip=skip, limit=limit)


@router.get(
    "/candidates/{candidate_id}",
    summary="Get detailed candidate information by ID",
)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    """Retrieve a single candidate including parsed resumes and screening history."""
    candidate = candidate_service.get_candidate_by_id(db, candidate_id)
    if not candidate:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")
    return candidate


@router.get(
    "/results/{result_id}",
    summary="Get match result evaluation details by ID",
)
def get_result(result_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific match evaluation by its record ID."""
    result = candidate_service.get_match_result_by_id(db, result_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match result not found")
    return result
