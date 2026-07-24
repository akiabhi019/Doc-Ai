# DocAI – AI Document Analyzer

DocAI is a full-stack web app that lets you upload a PDF, generate an AI
summary, extract keywords, and chat with the document — all running
locally using **Ollama** and the **qwen2.5:3b** model (no external API
keys or cloud costs required).

---

## Tech Stack

**Frontend:** React (Vite) · Axios · CSS (glassmorphism dashboard UI)
**Backend:** FastAPI · Python · Uvicorn · PyMuPDF · Ollama · SQLite

---

## Folder Structure

```
docai/
├── README.md
├── backend/
│   ├── main.py            # FastAPI app & API routes
│   ├── ai.py               # Ollama (qwen2.5:3b) integration
│   ├── pdf_reader.py        # PDF text extraction (PyMuPDF)
│   ├── database.py          # SQLite data access layer
│   ├── models.py            # Pydantic request/response schemas
│   ├── requirements.txt
│   ├── uploads/              # Uploaded PDFs (created at runtime)
│   └── summaries/            # Generated .txt summaries
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── App.css
        ├── api.js            # Axios API client
        ├── pages/
        │   └── Home.jsx
        └── components/
            ├── Navbar.jsx
            ├── UploadBox.jsx
            ├── SummaryCard.jsx
            ├── KeywordCard.jsx
            └── ChatBox.jsx
```

---

## Prerequisites

1. **Python 3.10+**
2. **Node.js 18+** and npm
3. **Ollama** installed — https://ollama.com/download
4. Pull the model used by this project:
   ```bash
   ollama pull qwen2.5:3b
   ```
5. Start the Ollama server (if not already running as a background service):
   ```bash
   ollama serve
   ```

---

## Backend Setup

```bash
cd backend
python -m venv venv

# Activate the virtual environment
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows

pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

The API will be available at **http://localhost:8000**.
Interactive API docs (Swagger UI) are auto-generated at
**http://localhost:8000/docs**.

A `docai.db` SQLite file is created automatically on first run.

---

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The app will be available at **http://localhost:5173**.

> The frontend is hard-coded to call the backend at `http://localhost:8000`
> (see `src/api.js`). Update `BASE_URL` there if you deploy the backend
> elsewhere.

---

## Example API Requests

**Upload a PDF**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@/path/to/document.pdf"
```
```json
{
  "document_id": 1,
  "filename": "document.pdf",
  "characters_extracted": 5423,
  "message": "File uploaded and text extracted successfully."
}
```

**Generate a summary**
```bash
curl http://localhost:8000/api/summary/1
```

**Extract keywords**
```bash
curl http://localhost:8000/api/keywords/1
```

**Ask a question**
```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"document_id": 1, "question": "What is the main conclusion?"}'
```

**Download the summary as .txt**
```bash
curl -O -J http://localhost:8000/api/download-summary/1
```

---

## How It Works

1. **Upload** — The PDF is saved to `backend/uploads/` and its text is
   extracted with PyMuPDF (`pdf_reader.py`), then stored in SQLite.
2. **Summary / Keywords** — `ai.py` sends the extracted text to a local
   Ollama server running `qwen2.5:3b`, with prompts tuned for concise,
   factual output. Results are cached in the database and (for
   summaries) written to `backend/summaries/` as `.txt` files.
3. **Chat / Q&A** — Each question is sent to the model along with the
   document text as context, and the exchange is logged to the
   `chat_history` table.
4. **Frontend** — React components (`UploadBox`, `SummaryCard`,
   `KeywordCard`, `ChatBox`) call the backend via `axios` (`src/api.js`)
   and render loading, success, and error states for every action.

---

## Notes & Limitations

- Very long PDFs are truncated (~12,000 characters) before being sent
  to the model to keep responses fast and within context limits.
- Scanned/image-only PDFs with no embedded text layer are not
  supported (no OCR is included in this version).
- CORS is currently open (`allow_origins=["*"]`) for local development;
  restrict this in `main.py` before deploying to production.

---

## Project Overview

DocAI demonstrates a clean, modular full-stack architecture:
a stateless FastAPI backend with clearly separated concerns
(routing, database, PDF parsing, AI logic) and a React frontend
with reusable, single-responsibility components — all wired together
with a locally-hosted LLM for privacy-friendly, cost-free document
intelligence.
