/**
 * KeywordCard.jsx
 * ---------------
 * Displays the AI-extracted keywords/key phrases as pill-shaped tags.
 */

export default function KeywordCard({ keywords, loading, error, onGenerate, disabled }) {
  return (
    <div className="card">
      <div className="card-header">
        <h2>🏷️ Keywords</h2>
      </div>

      {!keywords?.length && !loading && !error && (
        <div className="card-empty">
          <p>No keywords extracted yet.</p>
          <button className="btn-primary" onClick={onGenerate} disabled={disabled}>
            Extract Keywords
          </button>
        </div>
      )}

      {loading && (
        <div className="card-loading">
          <div className="spinner" />
          <p>Extracting keywords…</p>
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

      {keywords?.length > 0 && !loading && (
        <div className="keyword-list">
          {keywords.map((kw, idx) => (
            <span className="keyword-pill" key={idx}>
              {kw}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
