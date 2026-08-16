import React from 'react';
import Header from './components/Header';
import HealthStatus from './components/HealthStatus';
import CalculatorWorkflow from './components/calculator/CalculatorWorkflow';
import PlatformOverview from './components/PlatformOverview';
import Footer from './components/Footer';
import { ArrowRight, Sparkles, Terminal, Calculator, Compass } from 'lucide-react';

export default function App() {
  return (
    <div className="app-layout">
      <Header />

      <main>
        {/* Hero Section */}
        <section className="hero-section">
          <div className="container">
            <div className="badge-wrapper">
              <div className="brand-badge">
                <span className="pulse-dot"></span>
                <span>Decision Support Platform • Milestone 1</span>
              </div>
            </div>

            {/* Required Primary Heading */}
            <h1 className="hero-title">CarbonPositive AI</h1>

            {/* Required Subtitle */}
            <h2 className="hero-subtitle">
              Intelligent Geo-Spatial Afforestation Planning
            </h2>

            <p className="hero-description">
              An India-scale intelligent geo-spatial decision support platform for
              carbon-neutral and carbon-positive afforestation. Plan emissions baseline,
              quantify net-positive ambition targets, and estimate ecological tree planting requirements.
            </p>

            <div className="cta-group">
              <a href="#calculator" className="btn btn-primary">
                <Calculator size={17} />
                Open Carbon Calculator
                <ArrowRight size={16} />
              </a>

              <a
                href="http://localhost:8000/docs"
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-secondary"
              >
                <Terminal size={17} />
                API Documentation (Swagger)
              </a>
            </div>

            {/* Live Backend Connection Indicator */}
            <HealthStatus />
          </div>
        </section>

        {/* Milestone 1 Calculator Suite */}
        <CalculatorWorkflow />

        {/* Platform Overview Pillars & Roadmap */}
        <PlatformOverview />
      </main>

      <Footer />
    </div>
  );
}
