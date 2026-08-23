"""
End-to-End Screening Service.
Coordinates PDF extraction, structured parsing, baseline evaluation,
semantic LLM evaluation, DB persistence, and candidate ranking.
"""
from typing import List, Tuple, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from backend.app.parsers.pdf_extractor import pdf_extractor
from backend.app.parsers.resume_parser import resume_parser
from backend.app.parsers.job_parser import job_parser
from backend.app.matching.baseline_matcher import baseline_matcher
from backend.app.matching.semantic_matcher import semantic_matcher
from backend.app.matching.scorer import scorer
from backend.app.matching.ranker import candidate_ranker
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile
from backend.app.schemas.matching import FinalMatchResult, ScreeningResponse
from backend.app.database.models import (
    Candidate,
    Resume,
    ParsedResume,
    JobDescription,
    MatchResult,
)
from backend.app.llm.factory import get_llm_provider
from backend.app.core.logging import logger


class ScreeningService:
    """Orchestrator for candidate screening and ranking workflows."""

    def screen_resumes(
        self,
        db: Session,
        files_data: List[Tuple[str, bytes]],  # List of (filename, file_bytes)
        job_text: str,
        job_title_hint: Optional[str] = None,
    ) -> ScreeningResponse:
        """
        Processes uploaded resume files against a job description.
        Persists all entities into the database and returns ranked results.
        """
        logger.info(f"Starting screening run with {len(files_data)} file(s)...")

        # 1. Parse Job Description
        job_profile = job_parser.parse(job_text, default_title=job_title_hint)
        
        # 2. Persist Job Description
        db_job = JobDescription(
            job_title=job_profile.job_title,
            raw_text=job_text,
            structured_data=job_profile.model_dump(),
        )
        db.add(db_job)
        db.flush()  # Populates db_job.id

        match_results: List[FinalMatchResult] = []

        # 3. Process each resume
        for filename, file_bytes in files_data:
            try:
                # 3a. PDF Text Extraction
                extraction = pdf_extractor.extract_text_from_bytes(file_bytes, filename)
                
                # 3b. Structured Parsing
                candidate_profile = resume_parser.parse(extraction.text, filename=filename)

                # 3c. Persist Candidate & Resume in Database
                db_candidate = Candidate(
                    name=candidate_profile.name or "Unknown Candidate",
                    email=candidate_profile.email,
                    phone=candidate_profile.phone,
                    location=candidate_profile.location,
                )
                db.add(db_candidate)
                db.flush()

                db_resume = Resume(
                    candidate_id=db_candidate.id,
                    filename=filename,
                    extracted_text=extraction.text,
                    page_count=extraction.page_count,
                )
                db.add(db_resume)
                db.flush()

                db_parsed = ParsedResume(
                    resume_id=db_resume.id,
                    structured_data=candidate_profile.model_dump(),
                )
                db.add(db_parsed)

                # 3d. Baseline Rule Matching
                baseline_eval = baseline_matcher.evaluate(candidate_profile, job_profile)

                # 3e. Semantic LLM Matching
                semantic_eval = semantic_matcher.evaluate(candidate_profile, job_profile)

                # 3f. Composite Final Scoring
                final_result = scorer.calculate_final_score(
                    baseline_eval=baseline_eval,
                    semantic_eval=semantic_eval,
                    candidate_profile=candidate_profile,
                    job_profile=job_profile,
                    candidate_id=db_candidate.id,
                    job_id=db_job.id,
                )

                # 3g. Persist Match Result
                db_match = MatchResult(
                    candidate_id=db_candidate.id,
                    job_id=db_job.id,
                    baseline_score=final_result.baseline_score,
                    semantic_score=final_result.semantic_score,
                    final_score=final_result.final_score,
                    recommendation=final_result.recommendation,
                    evaluation_data=final_result.model_dump(mode="json"),
                )
                db.add(db_match)
                match_results.append(final_result)

            except Exception as e:
                logger.error(f"Error screening file '{filename}': {str(e)}", exc_info=True)
                # Continue with other files if one fails

        # Commit all transactions
        db.commit()

        # 4. Rank Candidates Deterministically
        ranked_results = candidate_ranker.rank_candidates(match_results)

        # 5. Summarize Statistics
        shortlisted = sum(1 for r in ranked_results if r.recommendation == "SHORTLIST")
        review = sum(1 for r in ranked_results if r.recommendation == "REVIEW")
        rejected = sum(1 for r in ranked_results if r.recommendation == "REJECT")

        llm_provider = get_llm_provider()

        return ScreeningResponse(
            job_id=db_job.id,
            job_title=job_profile.job_title,
            job_profile=job_profile,
            total_candidates=len(ranked_results),
            shortlisted_count=shortlisted,
            review_count=review,
            rejected_count=rejected,
            rankings=ranked_results,
            llm_provider_used=llm_provider.get_provider_name(),
            created_at=datetime.now(timezone.utc),
        )


screening_service = ScreeningService()
