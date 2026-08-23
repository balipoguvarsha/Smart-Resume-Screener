"""
Pydantic schemas for candidate resume data models.
Ensures strict structural consistency and safe null/empty defaults when data is missing.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    institution: Optional[str] = Field(None, description="Name of university, college or school")
    degree: Optional[str] = Field(None, description="Degree earned, e.g. B.S., M.S., Ph.D.")
    field_of_study: Optional[str] = Field(None, description="Major or field of study, e.g. Computer Science")
    start_year: Optional[str] = Field(None, description="Start year")
    end_year: Optional[str] = Field(None, description="End/graduation year or Expected")
    gpa: Optional[str] = Field(None, description="GPA or grade if stated")


class ExperienceItem(BaseModel):
    company: Optional[str] = Field(None, description="Company or organization name")
    title: Optional[str] = Field(None, description="Job title / role")
    location: Optional[str] = Field(None, description="Location (City, State/Country or Remote)")
    start_date: Optional[str] = Field(None, description="Start date (Month/Year)")
    end_date: Optional[str] = Field(None, description="End date or Present")
    is_current: bool = Field(False, description="Whether this is the current job")
    description: Optional[str] = Field(None, description="Summary of accomplishments and impact")
    responsibilities: List[str] = Field(default_factory=list, description="List of bullet points / duties")
    technologies: List[str] = Field(default_factory=list, description="Technologies and tools used")


class ProjectItem(BaseModel):
    name: str = Field(..., description="Project name")
    description: Optional[str] = Field(None, description="Description of project objectives and results")
    role: Optional[str] = Field(None, description="Role in the project")
    technologies: List[str] = Field(default_factory=list, description="Technologies and tools used")
    link: Optional[str] = Field(None, description="URL or repository link if present")


class CertificationItem(BaseModel):
    name: str = Field(..., description="Certification or license name")
    issuer: Optional[str] = Field(None, description="Issuing organization, e.g. AWS, Microsoft")
    issue_date: Optional[str] = Field(None, description="Date issued")
    expiry_date: Optional[str] = Field(None, description="Date expiring")
    credential_id: Optional[str] = Field(None, description="Credential ID or URL")


class CandidateProfile(BaseModel):
    """
    Complete structured representation of a candidate parsed from a resume.
    Missing fields strictly default to None or empty lists (never invented).
    """
    name: Optional[str] = Field(None, description="Candidate full name")
    email: Optional[str] = Field(None, description="Primary email address")
    phone: Optional[str] = Field(None, description="Contact phone number")
    location: Optional[str] = Field(None, description="Candidate location or city/state")
    summary: Optional[str] = Field(None, description="Professional summary or objective")
    skills: List[str] = Field(default_factory=list, description="List of extracted technical and domain skills")
    education: List[EducationItem] = Field(default_factory=list, description="Educational background")
    experience: List[ExperienceItem] = Field(default_factory=list, description="Professional work history")
    projects: List[ProjectItem] = Field(default_factory=list, description="Key projects")
    certifications: List[CertificationItem] = Field(default_factory=list, description="Certifications and licenses")
    raw_text: Optional[str] = Field(None, description="Raw extracted text from PDF")


class ResumeExtractionResult(BaseModel):
    """
    Result of raw text extraction from a resume file.
    """
    filename: str
    page_count: int
    character_count: int
    text: str
    is_valid: bool
    warning_message: Optional[str] = None
