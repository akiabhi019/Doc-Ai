/**
 * Home.jsx
 * --------
 * The main dashboard page. Owns all application state (uploaded
 * document, summary, keywords, chat history) and coordinates calls
 * to the backend via api.js. Child components are kept "dumb" and
 * simply render whatever state/handlers are passed to them.
 */

import { useState } from "react";
import UploadBox from "../components/UploadBox.jsx";
import SummaryCard from "../components/SummaryCard.jsx";
import KeywordCard from "../components/KeywordCard.jsx";
import ChatBox from "../components/ChatBox.jsx";
import {
  uploadPdf,
  fetchSummary,
  fetchKeywords,
  askQuestion,
  getDownloadSummaryUrl,
  getErrorMessage,
} from "../api.js";

export default function Home() {
  // Document state
  const [documentId, setDocumentId] = useState(null);
  const [fileName, setFileName] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  // Summary state
  const [summary, setSummary] = useState(null);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState(null);

  // Keywords state
  const [keywords, setKeywords] = useState([]);
  const [keywordsLoading, setKeywordsLoading] = useState(false);
  const [keywordsError, setKeywordsError] = useState(null);

  // Chat state
  const [messages, setMessages] = useState([]);
  const [asking, setAsking] = useState(false);

  const resetDocumentState = () => {
    setSummary(null);
    setSummaryError(null);
    setKeywords([]);
    setKeywordsError(null);
    setMessages([]);
  };

  const handleFileSelected = async (file) => {
    setUploading(true);
    setUploadError(null);
    resetDocumentState();

    try {
      const data = await uploadPdf(file);
      setDocumentId(data.document_id);
      setFileName(data.filename);
    } catch (err) {
      setUploadError(getErrorMessage(err));
      setDocumentId(null);
      setFileName(null);
    } finally {
      setUploading(false);
    }
  };

  const handleGenerateSummary = async () => {
    if (!documentId) return;
    setSummaryLoading(true);
    setSummaryError(null);
    try {
      const data = await fetchSummary(documentId);
      setSummary(data.summary);
    } catch (err) {
      setSummaryError(getErrorMessage(err));
    } finally {
      setSummaryLoading(false);
    }
  };

  const handleGenerateKeywords = async () => {
    if (!documentId) return;
    setKeywordsLoading(true);
    setKeywordsError(null);
    try {
      const data = await fetchKeywords(documentId);
      setKeywords(data.keywords);
    } catch (err) {
      setKeywordsError(getErrorMessage(err));
    } finally {
      setKeywordsLoading(false);
    }
  };

  const handleAsk = async (question) => {
    if (!documentId) return;
    setAsking(true);
    try {
      const data = await askQuestion(documentId, question);
      setMessages((prev) => [...prev, { question, answer: data.answer }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { question, answer: `⚠ ${getErrorMessage(err)}` },
      ]);
    } finally {
      setAsking(false);
    }
  };

  const handleDownload = () => {
    if (!documentId) return;
    window.open(getDownloadSummaryUrl(documentId), "_blank");
  };

  return (
    <main className="home">
      <section className="hero">
        <h1>Analyze any PDF with AI</h1>
        <p>Upload a document to generate summaries, keywords, and ask questions instantly.</p>
      </section>

      <UploadBox
        onFileSelected={handleFileSelected}
        uploading={uploading}
        uploadedFileName={fileName}
      />

      {uploadError && <p className="global-error">⚠ {uploadError}</p>}

      <div className="dashboard-grid">
        <SummaryCard
          summary={summary}
          loading={summaryLoading}
          error={summaryError}
          onGenerate={handleGenerateSummary}
          onDownload={handleDownload}
          disabled={!documentId}
        />
        <KeywordCard
          keywords={keywords}
          loading={keywordsLoading}
          error={keywordsError}
          onGenerate={handleGenerateKeywords}
          disabled={!documentId}
        />
      </div>

      <ChatBox
        messages={messages}
        onAsk={handleAsk}
        asking={asking}
        disabled={!documentId}
      />
    </main>
  );
}
