"""
Candidate and Match Result retrieval service.
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from backend.app.database.models import Candidate, Resume, ParsedResume, MatchResult, JobDescription
from backend.app.schemas.matching import FinalMatchResult


class CandidateService:
    """Service for querying stored candidate records and historical screening results."""

    @staticmethod
    def get_all_candidates(db: Session, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """List candidates with recent resumes and match scores."""
        candidates = db.query(Candidate).offset(skip).limit(limit).all()
        results = []
        for c in candidates:
            latest_resume = c.resumes[0] if c.resumes else None
            latest_match = c.match_results[-1] if c.match_results else None
            results.append({
                "id": c.id,
                "name": c.name,
                "email": c.email,
                "phone": c.phone,
                "location": c.location,
                "created_at": c.created_at,
                "latest_resume_filename": latest_resume.filename if latest_resume else None,
                "latest_score": latest_match.final_score if latest_match else None,
                "latest_recommendation": latest_match.recommendation if latest_match else None,
            })
        return results

    @staticmethod
    def get_candidate_by_id(db: Session, candidate_id: int) -> Optional[Dict[str, Any]]:
        """Get full candidate details including parsed profile and match histories."""
        c = db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not c:
            return None

        resumes_data = []
        for r in c.resumes:
            parsed = r.parsed_resume.structured_data if r.parsed_resume else None
            resumes_data.append({
                "id": r.id,
                "filename": r.filename,
                "page_count": r.page_count,
                "extracted_text": r.extracted_text,
                "structured_data": parsed,
                "created_at": r.created_at,
            })

        matches_data = []
        for m in c.match_results:
            matches_data.append({
                "id": m.id,
                "job_id": m.job_id,
                "job_title": m.job.job_title if m.job else "Unknown",
                "baseline_score": m.baseline_score,
                "semantic_score": m.semantic_score,
                "final_score": m.final_score,
                "recommendation": m.recommendation,
                "evaluation_data": m.evaluation_data,
                "created_at": m.created_at,
            })

        return {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "location": c.location,
            "created_at": c.created_at,
            "resumes": resumes_data,
            "matches": matches_data,
        }

    @staticmethod
    def get_match_result_by_id(db: Session, result_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific match result by ID."""
        match = db.query(MatchResult).filter(MatchResult.id == result_id).first()
        if not match:
            return None
        return {
            "id": match.id,
            "candidate_id": match.candidate_id,
            "candidate_name": match.candidate.name if match.candidate else "Unknown",
            "job_id": match.job_id,
            "job_title": match.job.job_title if match.job else "Unknown",
            "baseline_score": match.baseline_score,
            "semantic_score": match.semantic_score,
            "final_score": match.final_score,
            "recommendation": match.recommendation,
            "evaluation_data": match.evaluation_data,
            "created_at": match.created_at,
        }


candidate_service = CandidateService()
