"""
Pydantic schemas for job descriptions and parsed requirements.
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class JobProfile(BaseModel):
    """
    Structured representation of a parsed job description.
    """
    job_title: str = Field(..., description="Target job title")
    department: Optional[str] = Field(None, description="Department or team name")
    required_skills: List[str] = Field(default_factory=list, description="Must-have technical and domain skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have or bonus skills")
    education_requirements: List[str] = Field(default_factory=list, description="Degree or academic requirements")
    experience_requirements: List[str] = Field(default_factory=list, description="Years of experience or seniority criteria")
    responsibilities: List[str] = Field(default_factory=list, description="Core responsibilities and duties")
    raw_text: Optional[str] = Field(None, description="Original job description text")


class JobCreateRequest(BaseModel):
    """Request payload to create/parse a job description."""
    job_title: Optional[str] = Field(None, description="Optional job title if known in advance")
    raw_text: str = Field(..., min_length=10, description="Raw job description text")


class JobResponse(BaseModel):
    """API response for a stored or processed job description."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_title: str
    raw_text: str
    structured_data: JobProfile
    created_at: datetime
