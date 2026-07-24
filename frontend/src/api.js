/**
 * api.js
 * ------
 * Centralized Axios instance and API helper functions for talking to
 * the DocAI FastAPI backend. Keeping all HTTP calls here means the
 * components stay focused purely on UI/state logic.
 */

import axios from "axios";

const BASE_URL = "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120000, // AI generation can take a while on local models
});

/** Uploads a PDF file and returns { document_id, filename, characters_extracted } */
export async function uploadPdf(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await api.post("/api/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}

/** Fetches (or triggers generation of) the AI summary for a document */
export async function fetchSummary(documentId) {
  const res = await api.get(`/api/summary/${documentId}`);
  return res.data;
}

/** Fetches (or triggers generation of) AI keywords for a document */
export async function fetchKeywords(documentId) {
  const res = await api.get(`/api/keywords/${documentId}`);
  return res.data;
}

/** Asks a question about a document and returns the AI's answer */
export async function askQuestion(documentId, question) {
  const res = await api.post("/api/ask", {
    document_id: documentId,
    question,
  });
  return res.data;
}

/** Returns the direct download URL for a document's summary .txt file */
export function getDownloadSummaryUrl(documentId) {
  return `${BASE_URL}/api/download-summary/${documentId}`;
}

/** Extracts a human-readable error message from an Axios error */
export function getErrorMessage(error) {
  if (error.response && error.response.data && error.response.data.detail) {
    return error.response.data.detail;
  }
  if (error.code === "ECONNABORTED") {
    return "The request timed out. The AI model may be taking longer than expected.";
  }
  if (error.message === "Network Error") {
    return "Cannot reach the backend. Is the FastAPI server running on port 8000?";
  }
  return error.message || "An unexpected error occurred.";
}

export default api;
