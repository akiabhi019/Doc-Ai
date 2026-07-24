/**
 * Navbar.jsx
 * ----------
 * Top navigation bar showing the DocAI brand and a short tagline.
 */

export default function Navbar() {
  return (
    <header className="navbar">
      <div className="navbar-inner">
        <div className="navbar-brand">
          <span className="navbar-logo">🧠</span>
          <span className="navbar-title">DocAI</span>
        </div>
        <span className="navbar-tagline">AI Document Analyzer</span>
      </div>
    </header>
  );
}
