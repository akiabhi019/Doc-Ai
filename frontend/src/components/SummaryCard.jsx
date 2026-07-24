/**
 * SummaryCard.jsx
 * ---------------
 * Displays the AI-generated summary for the uploaded document, along
 * with a button to download it as a .txt file. Handles its own
 * loading/error/empty states based on props passed from Home.jsx.
 */

export default function SummaryCard({ summary, loading, error, onGenerate, onDownload, disabled }) {
  return (
    <div className="card">
      <div className="card-header">
        <h2>📝 Summary</h2>
        {summary && (
          <button className="btn-secondary" onClick={onDownload}>
            ⬇ Download .txt
          </button>
        )}
      </div>

      {!summary && !loading && !error && (
        <div className="card-empty">
          <p>No summary generated yet.</p>
          <button className="btn-primary" onClick={onGenerate} disabled={disabled}>
            Generate Summary
          </button>
        </div>
      )}

      {loading && (
        <div className="card-loading">
          <div className="spinner" />
          <p>Generating AI summary…</p>
        </div>
      )}

      {error && (
        <div className="card-error">
          <p>⚠ {error}</p>
          <button className="btn-primary" onClick={onGenerate} disabled={disabled}>
            Retry
          </button>
        </div>
      )}

      {summary && !loading && (
        <p className="card-text">{summary}</p>
      )}
    </div>
  );
}
