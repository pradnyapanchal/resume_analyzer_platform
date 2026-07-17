"""
pdf_parser.py
-------------
Extracts plain text from an uploaded resume PDF.

Uses pdfplumber as the primary engine (better at preserving layout/spacing,
which matters for resumes with columns). Falls back to PyPDF2 if pdfplumber
fails on a malformed/odd PDF, so parsing rarely hard-fails.
"""
import pdfplumber
from PyPDF2 import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    """
    Returns all text found in the PDF at `file_path`, page by page,
    joined with double newlines. Raises ValueError if no text could
    be extracted at all (e.g. a scanned/image-only PDF with no OCR).
    """
    text = _extract_with_pdfplumber(file_path)
    if not text.strip():
        text = _extract_with_pypdf2(file_path)

    if not text.strip():
        raise ValueError(
            "Could not extract any text from this PDF. It may be a scanned "
            "image without a text layer — try a text-based PDF export."
        )
    return text


def _extract_with_pdfplumber(file_path: str) -> str:
    pages_text = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                pages_text.append(page_text)
    except Exception:
        return ""
    return "\n\n".join(pages_text)


def _extract_with_pypdf2(file_path: str) -> str:
    pages_text = []
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            pages_text.append(page.extract_text() or "")
    except Exception:
        return ""
    return "\n\n".join(pages_text)


def clean_text(raw_text: str) -> str:
    """Collapse excessive whitespace/blank lines so downstream NLP works cleanly."""
    lines = [line.strip() for line in raw_text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)
