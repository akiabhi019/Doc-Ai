"""
pdf_reader.py
-------------
Responsible for extracting plain text from uploaded PDF files using
PyMuPDF (imported as `fitz`). Isolated in its own module so the
extraction strategy can be swapped out later (e.g. OCR fallback)
without touching API or AI logic.
"""

import fitz  # PyMuPDF
from fastapi import HTTPException


def extract_text_from_pdf(file_path: str) -> str:
    """
    Opens a PDF file from disk and extracts all readable text.

    Args:
        file_path: Absolute or relative path to the PDF file on disk.

    Returns:
        The concatenated plain text of every page, separated by
        double newlines.

    Raises:
        HTTPException: If the file cannot be opened or contains no
        extractable text (e.g. a scanned image-only PDF).
    """
    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        raise HTTPException(
            status_code=400, detail=f"Could not open PDF file: {exc}"
        )

    try:
        pages_text = []
        for page_number in range(len(doc)):
            page = doc.load_page(page_number)
            text = page.get_text("text")
            if text.strip():
                pages_text.append(text.strip())

        full_text = "\n\n".join(pages_text)

        if not full_text.strip():
            raise HTTPException(
                status_code=422,
                detail=(
                    "No extractable text found in this PDF. "
                    "It may be a scanned/image-only document."
                ),
            )

        return full_text
    finally:
        doc.close()
