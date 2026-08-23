"""
Resume extraction and parsing API routes.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from backend.app.parsers.pdf_extractor import pdf_extractor, PDFExtractionError
from backend.app.parsers.resume_parser import resume_parser
from backend.app.schemas.resume import ResumeExtractionResult, CandidateProfile
from backend.app.core.logging import logger

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post(
    "/extract",
    response_model=ResumeExtractionResult,
    summary="Extract text from a resume PDF",
)
async def extract_resume_text(file: UploadFile = File(...)):
    """Accepts a single PDF resume and extracts raw text with page metrics."""
    try:
        content = await file.read()
        result = pdf_extractor.extract_text_from_bytes(content, file.filename)
        return result
    except PDFExtractionError as e:
        logger.warning(f"PDF extraction error: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected extraction failure: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error processing '{file.filename}': {str(e)}",
        )


@router.post(
    "/parse",
    response_model=CandidateProfile,
    summary="Extract and parse resume PDF into structured candidate data",
)
async def parse_resume(file: UploadFile = File(...)):
    """Extracts PDF text and parses it into a structured CandidateProfile model."""
    try:
        content = await file.read()
        extraction = pdf_extractor.extract_text_from_bytes(content, file.filename)
        profile = resume_parser.parse(extraction.text, filename=file.filename)
        return profile
    except PDFExtractionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Resume parsing error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse resume: {str(e)}",
        )
