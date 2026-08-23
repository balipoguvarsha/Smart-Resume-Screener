"""
Unit tests for PDF extraction service.
"""
import pytest
import os
from backend.app.parsers.pdf_extractor import pdf_extractor, PDFExtractionError


def test_extract_valid_pdf():
    pdf_path = os.path.join("samples", "candidate_1_alex_chen_senior_backend.pdf")
    assert os.path.exists(pdf_path), "Sample PDF should exist"
    
    with open(pdf_path, "rb") as f:
        file_bytes = f.read()

    result = pdf_extractor.extract_text_from_bytes(file_bytes, "candidate_1_alex_chen_senior_backend.pdf")
    
    assert result.is_valid is True
    assert result.page_count >= 1
    assert result.character_count > 100
    assert "Alex Chen" in result.text
    assert "FastAPI" in result.text
    assert "PostgreSQL" in result.text


def test_extract_non_pdf_file():
    with pytest.raises(PDFExtractionError) as exc_info:
        pdf_extractor.extract_text_from_bytes(b"hello world", "resume.txt")
    assert "Only PDF files are supported" in str(exc_info.value)


def test_extract_empty_bytes():
    with pytest.raises(PDFExtractionError) as exc_info:
        pdf_extractor.extract_text_from_bytes(b"", "empty.pdf")
    assert "is empty (0 bytes)" in str(exc_info.value)


def test_extract_corrupted_pdf():
    # File with .pdf extension but invalid header
    with pytest.raises(PDFExtractionError) as exc_info:
        pdf_extractor.extract_text_from_bytes(b"Not a valid PDF header content", "corrupted.pdf")
    assert "valid PDF signature header" in str(exc_info.value)


def test_extract_empty_pdf_document():
    pdf_path = os.path.join("samples", "empty_document.pdf")
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            file_bytes = f.read()
        result = pdf_extractor.extract_text_from_bytes(file_bytes, "empty_document.pdf")
        # Empty document might have 0 text but valid PDF format
        assert result.page_count >= 1
        assert result.character_count < 50
        assert result.warning_message is not None
