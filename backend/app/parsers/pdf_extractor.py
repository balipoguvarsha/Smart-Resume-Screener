"""
Dedicated PDF Resume text extraction service using PyMuPDF (fitz).
Provides validation, multi-page extraction, corrupted file recovery, and diagnostic warnings.
"""
from typing import Tuple
import fitz  # PyMuPDF
from backend.app.schemas.resume import ResumeExtractionResult
from backend.app.core.logging import logger
from backend.app.core.config import get_settings


class PDFExtractionError(Exception):
    """Custom exception raised when PDF extraction fails validation or processing."""
    pass


class PDFExtractor:
    """Service to safely extract structured text from PDF resume documents."""

    def __init__(self):
        self.settings = get_settings()

    def validate_file(self, file_bytes: bytes, filename: str) -> None:
        """
        Validate file extension, size, and magic bytes header.
        """
        # Check filename extension
        if not filename.lower().endswith(".pdf"):
            raise PDFExtractionError(f"Invalid file type for '{filename}'. Only PDF files are supported.")

        # Check file size
        if len(file_bytes) == 0:
            raise PDFExtractionError(f"File '{filename}' is empty (0 bytes).")

        if len(file_bytes) > self.settings.max_upload_size_bytes:
            max_mb = self.settings.MAX_UPLOAD_SIZE_MB
            raise PDFExtractionError(
                f"File '{filename}' exceeds maximum allowed size of {max_mb} MB ({len(file_bytes) / 1024 / 1024:.2f} MB provided)."
            )

        # Check PDF Magic Header (%PDF-)
        if not file_bytes.startswith(b"%PDF-"):
            raise PDFExtractionError(
                f"File '{filename}' does not contain a valid PDF signature header."
            )

    def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> ResumeExtractionResult:
        """
        Extracts clean text across all pages from PDF byte data.
        Handles multi-page documents, catches corruptions, and identifies scanned/empty PDFs.
        """
        self.validate_file(file_bytes, filename)

        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception as e:
            logger.error(f"PyMuPDF failed to open PDF document '{filename}': {str(e)}")
            raise PDFExtractionError(f"Corrupted or password-protected PDF document '{filename}': {str(e)}")

        page_count = len(doc)
        if page_count == 0:
            doc.close()
            raise PDFExtractionError(f"PDF document '{filename}' contains 0 pages.")

        extracted_pages = []
        try:
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                # Extract text using PyMuPDF layout-preserving mode
                page_text = page.get_text("text")
                if page_text and page_text.strip():
                    extracted_pages.append(page_text.strip())
        except Exception as e:
            logger.error(f"Error while reading page content from '{filename}': {str(e)}")
            raise PDFExtractionError(f"Error extracting text from '{filename}': {str(e)}")
        finally:
            doc.close()

        full_text = "\n\n".join(extracted_pages).strip()
        character_count = len(full_text)

        warning_message = None
        if character_count == 0:
            warning_message = "Document contains no extractable text. It may be an image-only scan."
        elif character_count < 50:
            warning_message = "Document contains very little extractable text (<50 characters). Results may be limited."

        logger.info(
            f"Successfully extracted {character_count} chars across {page_count} page(s) from '{filename}'."
        )

        return ResumeExtractionResult(
            filename=filename,
            page_count=page_count,
            character_count=character_count,
            text=full_text,
            is_valid=character_count > 0,
            warning_message=warning_message,
        )


# Global singleton instance
pdf_extractor = PDFExtractor()
