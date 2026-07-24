import Navbar from "./components/Navbar.jsx";
import Home from "./pages/Home.jsx";

export default function App() {
  return (
    <div className="app-shell">
      <Navbar />
      <Home />
      <footer className="footer">
        Built with FastAPI, React &amp; Ollama (qwen2.5:3b) — DocAI © 2026
      </footer>
    </div>
  );
}
