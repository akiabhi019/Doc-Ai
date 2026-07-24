"""
ai.py
-----
All AI/LLM logic for DocAI lives here. We use the local `ollama`
Python client to talk to a locally running Ollama server hosting the
`qwen2.5:3b` model. Keeping this isolated means the rest of the app
never needs to know which model or provider is being used.

Prerequisites (see README.md):
    1. Ollama installed and running (`ollama serve`)
    2. Model pulled locally:  `ollama pull qwen2.5:3b`
"""

import ollama
from fastapi import HTTPException

MODEL_NAME = "qwen2.5:3b"

# qwen2.5:3b has a limited context window in practice; we truncate very
# large documents to keep prompts fast and within context limits.
# This is a simple, dependency-free alternative to full chunk-based RAG.
MAX_CONTEXT_CHARS = 12000


def _truncate(text: str, limit: int = MAX_CONTEXT_CHARS) -> str:
    """Truncates text to a safe character limit for prompting."""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n\n[...document truncated for length...]"


def _chat(prompt: str, system: str) -> str:
    """
    Thin wrapper around ollama.chat with consistent error handling.

    Args:
        prompt: The user-facing prompt / question / instructions.
        system: The system instruction that sets the model's behavior.

    Returns:
        The model's text response, stripped of leading/trailing whitespace.
    """
    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        return response["message"]["content"].strip()
    except Exception as exc:
        # Most common cause: Ollama server not running, or model not pulled.
        raise HTTPException(
            status_code=503,
            detail=(
                "AI service unavailable. Make sure Ollama is running "
                f"('ollama serve') and the '{MODEL_NAME}' model is pulled "
                f"('ollama pull {MODEL_NAME}'). Original error: {exc}"
            ),
        )


def generate_summary(document_text: str) -> str:
    """
    Generates a concise, well-structured summary of the document text.
    """
    text = _truncate(document_text)
    system = (
        "You are DocAI, an expert document summarization assistant. "
        "Produce clear, accurate, well-structured summaries in plain "
        "language without inventing facts not present in the source text."
    )
    prompt = (
        "Summarize the following document in 150-250 words. "
        "Use short paragraphs or bullet points where helpful, and "
        "capture the main ideas, purpose, and key conclusions.\n\n"
        f"DOCUMENT:\n{text}"
    )
    return _chat(prompt, system)


def extract_keywords(document_text: str) -> list[str]:
    """
    Extracts the most important keywords/key phrases from the document.
    Returns a clean Python list of strings.
    """
    text = _truncate(document_text)
    system = (
        "You are DocAI, an assistant that extracts the most important "
        "keywords and key phrases from documents. Respond ONLY with a "
        "comma-separated list of 8-15 keywords/phrases. No numbering, "
        "no extra commentary, no explanations."
    )
    prompt = f"Extract the most important keywords from this document:\n\n{text}"

    raw = _chat(prompt, system)

    # Parse the comma-separated response into a clean list
    keywords = [kw.strip(" .\n-") for kw in raw.split(",") if kw.strip(" .\n-")]
    return keywords


def answer_question(document_text: str, question: str) -> str:
    """
    Answers a user's question using the document text as context.
    If the answer isn't in the document, the model is instructed to say so.
    """
    text = _truncate(document_text)
    system = (
        "You are DocAI, a helpful assistant that answers questions strictly "
        "based on the provided document. If the answer cannot be found in "
        "the document, clearly say so instead of guessing."
    )
    prompt = (
        f"DOCUMENT:\n{text}\n\n"
        f"QUESTION: {question}\n\n"
        "Answer the question using only information from the document above."
    )
    return _chat(prompt, system)
