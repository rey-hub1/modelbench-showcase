import { NavLink, Route, Routes } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import History from "./pages/History";
import Models from "./pages/Models";
import NewRun from "./pages/NewRun";
import RunDetail from "./pages/RunDetail";

/** Shell aplikasi: navigasi + routing empat halaman inti. */
export default function App() {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <header
        style={{
          borderBottom: "1px solid var(--mb-border)",
          background: "var(--mb-surface)",
          padding: "var(--mb-space-2) var(--mb-space-3)",
        }}
      >
        <nav style={{ display: "flex", gap: "var(--mb-space-3)", alignItems: "center" }}>
          <strong style={{ fontSize: "1rem" }}>ModelBench</strong>
          <NavLink to="/">Dashboard</NavLink>
          <NavLink to="/runs/new">New Run</NavLink>
          <NavLink to="/history">History</NavLink>
          <NavLink to="/models">Models</NavLink>
        </nav>
      </header>

      <main
        style={{
          flex: 1,
          padding: "var(--mb-space-3)",
          maxWidth: "1200px",
          width: "100%",
          margin: "0 auto",
        }}
      >
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/runs/new" element={<NewRun />} />
          <Route path="/runs/:runId" element={<RunDetail />} />
          <Route path="/history" element={<History />} />
          <Route path="/models" element={<Models />} />
        </Routes>
      </main>
    </div>
  );
}
