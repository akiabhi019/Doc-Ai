"""
database.py
-----------
Handles all SQLite database interactions for DocAI.

Responsibilities:
- Initialize the SQLite database and required tables
- Provide CRUD helper functions for documents and chat history

We use the built-in `sqlite3` module (no ORM) to keep the project
lightweight and dependency-free, while still keeping the data access
logic isolated in this single module (clean architecture principle).
"""

import sqlite3
from contextlib import contextmanager
from typing import Optional, List, Dict, Any
from datetime import datetime

DB_PATH = "docai.db"


@contextmanager
def get_connection():
    """
    Context manager that yields a SQLite connection and guarantees
    it is closed properly, even if an exception occurs.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # allows dict-like access to rows
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """
    Creates the required tables if they do not already exist.
    Called once on application startup (see main.py).
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Stores every uploaded PDF document and its derived AI content
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                extracted_text TEXT,
                summary TEXT,
                keywords TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

        # Stores the Q&A chat history tied to a specific document
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (document_id) REFERENCES documents (id)
            )
            """
        )


# ---------------------------------------------------------------------
# Document helpers
# ---------------------------------------------------------------------

def create_document(filename: str, filepath: str, extracted_text: str) -> int:
    """Inserts a new document record and returns its generated ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO documents (filename, filepath, extracted_text, summary, keywords, created_at)
            VALUES (?, ?, ?, NULL, NULL, ?)
            """,
            (filename, filepath, extracted_text, datetime.utcnow().isoformat()),
        )
        return cursor.lastrowid


def get_document(document_id: int) -> Optional[Dict[str, Any]]:
    """Fetches a single document by ID. Returns None if not found."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM documents WHERE id = ?", (document_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def list_documents() -> List[Dict[str, Any]]:
    """Returns metadata (no full text) for all uploaded documents."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, filename, created_at FROM documents ORDER BY created_at DESC"
        )
        return [dict(row) for row in cursor.fetchall()]


def update_summary(document_id: int, summary: str) -> None:
    """Persists a generated summary for a document."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE documents SET summary = ? WHERE id = ?", (summary, document_id)
        )


def update_keywords(document_id: int, keywords: str) -> None:
    """Persists generated keywords (stored as a comma-separated string)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE documents SET keywords = ? WHERE id = ?", (keywords, document_id)
        )


# ---------------------------------------------------------------------
# Chat history helpers
# ---------------------------------------------------------------------

def save_chat(document_id: int, question: str, answer: str) -> None:
    """Stores a single question/answer exchange for a document."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO chat_history (document_id, question, answer, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (document_id, question, answer, datetime.utcnow().isoformat()),
        )


def get_chat_history(document_id: int) -> List[Dict[str, Any]]:
    """Returns the full chat history for a given document, oldest first."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT question, answer, created_at FROM chat_history
            WHERE document_id = ? ORDER BY created_at ASC
            """,
            (document_id,),
        )
        return [dict(row) for row in cursor.fetchall()]
