import React from 'react';
import { Layers, Activity, Calculator, Map, Compass } from 'lucide-react';

export default function Header() {
  return (
    <header className="navbar">
      <div className="container nav-container">
        <div className="brand-logo">
          <div className="logo-symbol">
            <Layers size={18} />
          </div>
          <span>CarbonPositive AI</span>
        </div>

        <nav className="nav-links">
          <a href="#calculator" className="nav-link">
            Carbon Calculator
          </a>
          <a href="#overview" className="nav-link">
            Architecture
          </a>
          <a href="#roadmap" className="nav-link">
            Roadmap
          </a>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noopener noreferrer"
            className="nav-link"
          >
            FastAPI Swagger
          </a>
          <a
            href="http://localhost:8000/api/health"
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-secondary"
            style={{ padding: '7px 16px', fontSize: '0.82rem' }}
          >
            <Activity size={13} color="#34d399" />
            API Health
          </a>
        </nav>
      </div>
    </header>
  );
}
