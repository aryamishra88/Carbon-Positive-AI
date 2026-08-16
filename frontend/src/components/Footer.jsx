import React from 'react';
import { Layers } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-content">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Layers size={18} color="#34d399" />
          <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
            CarbonPositive AI
          </span>
          <span>— India-Scale Geo-Spatial Decision Platform</span>
        </div>

        <div>
          <span>Milestone 1 • Clean Modular Architecture</span>
        </div>
      </div>
    </footer>
  );
}
