import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";

export function AppLayout({ children }: { children: ReactNode }) {
  return (
    <div className="shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Phase 1 MVP · Data + Search</p>
          <NavLink to="/" className="brand">
            Indian Legal Research
          </NavLink>
        </div>
        <nav>
          <NavLink to="/">Search</NavLink>
          <NavLink to="/sources">Sources</NavLink>
          <NavLink to="/ingestion">Ingestion</NavLink>
        </nav>
      </header>
      <main>{children}</main>
    </div>
  );
}
