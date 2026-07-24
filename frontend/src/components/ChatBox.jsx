/**
 * ChatBox.jsx
 * -----------
 * A simple chat-style interface for asking questions about the
 * uploaded document. Maintains its own input state; message history
 * and submit logic are controlled by the parent (Home.jsx) so the
 * conversation persists across re-renders.
 */

import { useState } from "react";

export default function ChatBox({ messages, onAsk, asking, disabled }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!question.trim() || asking) return;
    onAsk(question.trim());
    setQuestion("");
  };

  return (
    <div className="card chat-card">
      <div className="card-header">
        <h2>💬 Ask about this PDF</h2>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <p className="chat-placeholder">
            Upload a PDF and ask any question about its content.
          </p>
        )}

        {messages.map((m, idx) => (
          <div key={idx} className="chat-exchange">
            <div className="chat-bubble chat-question">{m.question}</div>
            <div className="chat-bubble chat-answer">{m.answer}</div>
          </div>
        ))}

        {asking && (
          <div className="chat-exchange">
            <div className="chat-bubble chat-answer chat-typing">
              <div className="spinner spinner-small" /> Thinking…
            </div>
          </div>
        )}
      </div>

      <form className="chat-input-row" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder={disabled ? "Upload a PDF first…" : "Ask a question about the document…"}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={disabled || asking}
        />
        <button type="submit" className="btn-primary" disabled={disabled || asking || !question.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}
