"""
models.py
---------
Pydantic schemas used for request validation and response serialization
across the DocAI API. Keeping these separate from database.py follows
clean architecture: data-access logic vs. API contract definitions.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class UploadResponse(BaseModel):
    """Response returned after a successful PDF upload."""
    document_id: int
    filename: str
    characters_extracted: int
    message: str = "File uploaded and text extracted successfully."


class SummaryResponse(BaseModel):
    """Response returned by the /summary endpoint."""
    document_id: int
    summary: str


class KeywordsResponse(BaseModel):
    """Response returned by the /keywords endpoint."""
    document_id: int
    keywords: List[str]


class AskRequest(BaseModel):
    """Request body for asking a question about a document."""
    document_id: int
    question: str = Field(..., min_length=1, description="The user's question about the PDF")


class AskResponse(BaseModel):
    """Response returned by the /ask endpoint."""
    document_id: int
    question: str
    answer: str


class DocumentSummaryItem(BaseModel):
    """Lightweight document metadata used in listing endpoints."""
    id: int
    filename: str
    created_at: str


class ErrorResponse(BaseModel):
    """Standard error response shape."""
    error: str
    detail: Optional[str] = None
