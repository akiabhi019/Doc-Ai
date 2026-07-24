/**
 * UploadBox.jsx
 * -------------
 * Handles PDF selection (via click or drag-and-drop) and triggers the
 * upload callback passed down from the parent page. Purely presentational
 * + local drag-state; all upload logic/state lives in Home.jsx.
 */

import { useRef, useState } from "react";

export default function UploadBox({ onFileSelected, uploading, uploadedFileName }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFiles = (files) => {
    if (!files || files.length === 0) return;
    const file = files[0];
    if (file.type !== "application/pdf") {
      alert("Please select a PDF file.");
      return;
    }
    onFileSelected(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <div
      className={`upload-box ${isDragging ? "dragging" : ""}`}
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf"
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />

      <div className="upload-icon">📄</div>

      {uploading ? (
        <>
          <p className="upload-title">Uploading &amp; extracting text…</p>
          <div className="spinner" />
        </>
      ) : uploadedFileName ? (
        <>
          <p className="upload-title">✅ {uploadedFileName}</p>
          <p className="upload-subtitle">Click or drop another PDF to replace it</p>
        </>
      ) : (
        <>
          <p className="upload-title">Drag &amp; drop your PDF here</p>
          <p className="upload-subtitle">or click to browse files (max 25MB)</p>
        </>
      )}
    </div>
  );
}
