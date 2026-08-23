"""
Pydantic schemas for baseline, semantic, and combined candidate evaluation & ranking.
"""
from typing import List, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field
from backend.app.schemas.resume import CandidateProfile
from backend.app.schemas.job import JobProfile


class MatchedRequirement(BaseModel):
    """Specific requirement satisfied by candidate evidence."""
    requirement: str = Field(..., description="Job requirement satisfied")
    requirement_type: Literal["required", "preferred", "experience", "education"] = Field("required")
    evidence: str = Field(..., description="Direct quote or proof from candidate resume")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Match confidence score")


class MissingRequirement(BaseModel):
    """Requirement not adequately demonstrated in candidate resume."""
    requirement: str = Field(..., description="Unfulfilled job requirement")
    requirement_type: Literal["required", "preferred", "experience", "education"] = Field("required")
    impact: Literal["critical", "moderate", "low"] = Field("moderate")


class BaselineEvaluation(BaseModel):
    """
    Deterministic rule-based evaluation results.
    Transparent, verifiable calculations based purely on keyword normalization,
    alias matching, and structured rule matching without LLM inference.
    """
    baseline_score: float = Field(..., ge=0.0, le=100.0, description="Normalized score 0-100")
    required_skills_match_pct: float = Field(0.0, ge=0.0, le=100.0)
    preferred_skills_match_pct: float = Field(0.0, ge=0.0, le=100.0)
    experience_years_matched: bool = Field(True)
    education_level_matched: bool = Field(True)
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    explanation: str = Field(..., description="Step-by-step mathematical calculation summary")


class SemanticEvaluation(BaseModel):
    """
    Semantic LLM evaluation results focusing on contextual meaning,
    depth of experience, transferrable skills, and qualitative depth.
    """
    overall_score: float = Field(..., ge=0.0, le=100.0, description="Semantic score 0-100")
    skills_score: float = Field(..., ge=0.0, le=100.0)
    experience_score: float = Field(..., ge=0.0, le=100.0)
    education_score: float = Field(..., ge=0.0, le=100.0)
    projects_score: float = Field(..., ge=0.0, le=100.0)
    matched_requirements: List[MatchedRequirement] = Field(default_factory=list)
    missing_requirements: List[MissingRequirement] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list, description="Top candidate strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Identified gaps or concerns")
    recommendation: Literal["SHORTLIST", "REVIEW", "REJECT"] = Field(..., description="Decision recommendation")
    justification: str = Field(..., description="Comprehensive reasoning explaining the evaluation")


class FinalMatchResult(BaseModel):
    """
    Final composite evaluation result combining baseline and semantic scores,
    with deterministic tie-breaking and rank assignment.
    """
    candidate_id: Optional[int] = None
    candidate_name: str = "Unknown Candidate"
    candidate_email: Optional[str] = None
    candidate_phone: Optional[str] = None
    candidate_location: Optional[str] = None
    job_id: Optional[int] = None
    job_title: str = "Job"
    
    baseline_score: float = Field(..., ge=0.0, le=100.0)
    semantic_score: float = Field(..., ge=0.0, le=100.0)
    final_score: float = Field(..., ge=0.0, le=100.0)
    recommendation: Literal["SHORTLIST", "REVIEW", "REJECT"]
    rank: Optional[int] = None

    baseline_evaluation: BaselineEvaluation
    semantic_evaluation: SemanticEvaluation
    candidate_profile: Optional[CandidateProfile] = None
    raw_resume_text: Optional[str] = None
    created_at: Optional[datetime] = None


class ScreeningResponse(BaseModel):
    """Summary and ranked candidate list for a completed screening run."""
    job_id: int
    job_title: str
    job_profile: JobProfile
    total_candidates: int
    shortlisted_count: int
    review_count: int
    rejected_count: int
    rankings: List[FinalMatchResult]
    llm_provider_used: str
    created_at: datetime
