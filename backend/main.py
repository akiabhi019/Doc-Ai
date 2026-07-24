"""
main.py
-------
Entry point for the DocAI FastAPI backend.

Exposes REST endpoints for:
    - Uploading a PDF and extracting its text
    - Generating an AI summary
    - Extracting AI keywords
    - Asking questions about a document (AI Q&A)
    - Downloading the generated summary as a .txt file
    - Listing previously uploaded documents

Run with:
    uvicorn main:app --reload --port 8000
"""

import os
import shutil
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

import database
import ai
from pdf_reader import extract_text_from_pdf
from models import (
    UploadResponse,
    SummaryResponse,
    KeywordsResponse,
    AskRequest,
    AskResponse,
    DocumentSummaryItem,
)

# ---------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------

app = FastAPI(
    title="DocAI - AI Document Analyzer",
    description="Upload PDFs, generate AI summaries/keywords, and chat with your documents.",
    version="1.0.0",
)

# Enable CORS so the Vite dev server (default http://localhost:5173)
# can talk to this API during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to your frontend's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
SUMMARY_DIR = "summaries"
ALLOWED_EXTENSION = ".pdf"
MAX_FILE_SIZE_MB = 25

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(SUMMARY_DIR, exist_ok=True)


@app.on_event("startup")
def on_startup():
    """Initializes the SQLite database tables when the server starts."""
    database.init_db()


# ---------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------

@app.get("/")
def root():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "DocAI backend running"}


# ---------------------------------------------------------------------
# Upload + text extraction
# ---------------------------------------------------------------------

@app.post("/api/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """
    Accepts a PDF upload, saves it to disk, extracts its text via
    PyMuPDF, and stores the record in SQLite.
    """
    if not file.filename.lower().endswith(ALLOWED_EXTENSION):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Generate a unique filename to avoid collisions
    safe_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_name)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {exc}")

    # Enforce a basic size limit after saving (simplest cross-platform way)
    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        os.remove(file_path)
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f}MB). Max allowed is {MAX_FILE_SIZE_MB}MB.",
        )

    # Extract text (raises HTTPException on failure)
    extracted_text = extract_text_from_pdf(file_path)

    document_id = database.create_document(
        filename=file.filename, filepath=file_path, extracted_text=extracted_text
    )

    return UploadResponse(
        document_id=document_id,
        filename=file.filename,
        characters_extracted=len(extracted_text),
    )


# ---------------------------------------------------------------------
# AI Summary
# ---------------------------------------------------------------------

@app.get("/api/summary/{document_id}", response_model=SummaryResponse)
def get_summary(document_id: int):
    """
    Generates (or returns a cached) AI summary for the given document.
    """
    doc = database.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if doc["summary"]:
        return SummaryResponse(document_id=document_id, summary=doc["summary"])

    summary = ai.generate_summary(doc["extracted_text"])
    database.update_summary(document_id, summary)

    # Also persist the summary as a downloadable .txt file
    summary_path = os.path.join(SUMMARY_DIR, f"summary_{document_id}.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary)

    return SummaryResponse(document_id=document_id, summary=summary)


# ---------------------------------------------------------------------
# AI Keywords
# ---------------------------------------------------------------------

@app.get("/api/keywords/{document_id}", response_model=KeywordsResponse)
def get_keywords(document_id: int):
    """
    Generates (or returns cached) AI-extracted keywords for the document.
    """
    doc = database.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if doc["keywords"]:
        keywords = [k.strip() for k in doc["keywords"].split(",") if k.strip()]
        return KeywordsResponse(document_id=document_id, keywords=keywords)

    keywords = ai.extract_keywords(doc["extracted_text"])
    database.update_keywords(document_id, ", ".join(keywords))

    return KeywordsResponse(document_id=document_id, keywords=keywords)


# ---------------------------------------------------------------------
# AI Q&A (Chat)
# ---------------------------------------------------------------------

@app.post("/api/ask", response_model=AskResponse)
def ask_question(payload: AskRequest):
    """
    Answers a free-form question about a previously uploaded document.
    """
    doc = database.get_document(payload.document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    answer = ai.answer_question(doc["extracted_text"], payload.question)
    database.save_chat(payload.document_id, payload.question, answer)

    return AskResponse(
        document_id=payload.document_id, question=payload.question, answer=answer
    )


# ---------------------------------------------------------------------
# Download summary as .txt
# ---------------------------------------------------------------------

@app.get("/api/download-summary/{document_id}")
def download_summary(document_id: int):
    """
    Downloads the previously generated summary as a plain text file.
    If a summary hasn't been generated yet, one is created on the fly.
    """
    doc = database.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    summary_path = os.path.join(SUMMARY_DIR, f"summary_{document_id}.txt")

    if not os.path.exists(summary_path):
        # Generate summary if it doesn't exist yet
        summary = doc["summary"] or ai.generate_summary(doc["extracted_text"])
        database.update_summary(document_id, summary)
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(summary)

    return FileResponse(
        path=summary_path,
        filename=f"{doc['filename'].rsplit('.', 1)[0]}_summary.txt",
        media_type="text/plain",
    )


# ---------------------------------------------------------------------
# List documents
# ---------------------------------------------------------------------

@app.get("/api/documents", response_model=list[DocumentSummaryItem])
def list_documents():
    """Returns metadata for all previously uploaded documents."""
    return database.list_documents()
