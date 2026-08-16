import React, { useState } from 'react';
import CarbonFootprintForm from './CarbonFootprintForm';
import CarbonTargetForm from './CarbonTargetForm';
import TreeRequirementForm from './TreeRequirementForm';
import {
  Calculator,
  Target,
  Trees,
  CheckCircle2,
  ArrowRight,
  Sparkles,
  FileSpreadsheet,
  Globe,
} from 'lucide-react';

export default function CalculatorWorkflow() {
  const [activeTab, setActiveTab] = useState('footprint'); // 'footprint' | 'target' | 'trees'

  // Results state across steps
  const [footprintResult, setFootprintResult] = useState(null);
  const [targetResult, setTargetResult] = useState(null);
  const [treeResult, setTreeResult] = useState(null);

  const handleFootprintCalculated = (res) => {
    setFootprintResult(res);
    // If target result was empty, automatically advance or prepare target
    if (!targetResult) {
      // Trigger default target calculation in background or prompt
    }
  };

  const handleTargetCalculated = (res) => {
    setTargetResult(res);
  };

  const handleTreesCalculated = (res) => {
    setTreeResult(res);
  };

  return (
    <section id="calculator" className="calculator-section">
      <div className="container">
        <div className="calc-section-header">
          <div className="badge-wrapper" style={{ marginBottom: '12px' }}>
            <div className="brand-badge">
              <Sparkles size={13} />
              <span>Milestone 1 • Interactive Calculator Suite</span>
            </div>
          </div>
          <h2 className="section-title">Afforestation Target & Carbon Calculator</h2>
          <p className="section-subtitle">
            A modular decision support pipeline connecting consumption parameters, carbon-positive ambition goals, and ecological planting estimates.
          </p>
        </div>

        {/* Tab Navigation Navigation Bar */}
        <div className="calc-nav-tabs">
          <button
            onClick={() => setActiveTab('footprint')}
            className={`calc-nav-tab ${activeTab === 'footprint' ? 'active' : ''}`}
          >
            <div className="tab-number">1</div>
            <div className="tab-info">
              <span className="tab-title">Carbon Footprint</span>
              <span className="tab-sub">
                {footprintResult
                  ? `${footprintResult.total_estimated_emissions} tCO2e/yr`
                  : 'Energy, Transport & Waste'}
              </span>
            </div>
            {footprintResult && <CheckCircle2 size={16} className="tab-check" />}
          </button>

          <button
            onClick={() => setActiveTab('target')}
            className={`calc-nav-tab ${activeTab === 'target' ? 'active' : ''}`}
          >
            <div className="tab-number">2</div>
            <div className="tab-info">
              <span className="tab-title">Carbon Ambition</span>
              <span className="tab-sub">
                {targetResult
                  ? `${targetResult.target_multiplier}x (${targetResult.required_annual_sequestration_target} tCO2e)`
                  : 'Neutral or Net-Positive'}
              </span>
            </div>
            {targetResult && <CheckCircle2 size={16} className="tab-check" />}
          </button>

          <button
            onClick={() => setActiveTab('trees')}
            className={`calc-nav-tab ${activeTab === 'trees' ? 'active' : ''}`}
          >
            <div className="tab-number">3</div>
            <div className="tab-info">
              <span className="tab-title">Tree Requirements</span>
              <span className="tab-sub">
                {treeResult
                  ? `${treeResult.estimated_number_trees_required.toLocaleString()} Saplings`
                  : 'Afforestation Density'}
              </span>
            </div>
            {treeResult && <CheckCircle2 size={16} className="tab-check" />}
          </button>
        </div>

        {/* Active Tab View */}
        <div className="calc-tab-content">
          {activeTab === 'footprint' && (
            <div>
              <CarbonFootprintForm
                onCalculated={handleFootprintCalculated}
                footprintResult={footprintResult}
              />
              {footprintResult && (
                <div className="tab-next-bar">
                  <span>Step 1 Complete: {footprintResult.total_estimated_emissions} tCO2e/yr baseline</span>
                  <button
                    onClick={() => setActiveTab('target')}
                    className="btn btn-primary"
                  >
                    Proceed to Ambition Target
                    <ArrowRight size={16} />
                  </button>
                </div>
              )}
            </div>
          )}

          {activeTab === 'target' && (
            <div>
              <CarbonTargetForm
                initialEmissions={footprintResult?.total_estimated_emissions || 5.6}
                onTargetCalculated={handleTargetCalculated}
                targetResult={targetResult}
              />
              {targetResult && (
                <div className="tab-next-bar">
                  <span>
                    Step 2 Complete: {targetResult.required_annual_sequestration_target} tCO2e/yr target
                  </span>
                  <button
                    onClick={() => setActiveTab('trees')}
                    className="btn btn-primary"
                  >
                    Proceed to Tree Requirements
                    <ArrowRight size={16} />
                  </button>
                </div>
              )}
            </div>
          )}

          {activeTab === 'trees' && (
            <div>
              <TreeRequirementForm
                initialTarget={targetResult?.required_annual_sequestration_target || 6.7}
                onTreesCalculated={handleTreesCalculated}
                treeResult={treeResult}
              />
            </div>
          )}
        </div>

        {/* Comprehensive Summary Dashboard Banner if all steps populated */}
        {footprintResult && targetResult && treeResult && (
          <div className="glass-panel summary-full-banner">
            <div className="summary-banner-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Globe size={22} color="#34d399" />
                <h3 style={{ color: '#ffffff', fontSize: '1.25rem' }}>
                  Afforestation Decision Summary
                </h3>
              </div>
              <span className="brand-badge">Scenario Consolidated</span>
            </div>

            <div className="summary-stats-grid">
              <div className="summary-stat-box">
                <div className="stat-label">Baseline Emissions</div>
                <div className="stat-value">{footprintResult.total_estimated_emissions}</div>
                <div className="stat-unit">tCO2e / year</div>
              </div>

              <div className="summary-stat-box">
                <div className="stat-label">Target Multiplier</div>
                <div className="stat-value" style={{ color: '#38bdf8' }}>
                  {targetResult.target_multiplier}x
                </div>
                <div className="stat-unit">{targetResult.target_type}</div>
              </div>

              <div className="summary-stat-box">
                <div className="stat-label">Annual Sequestration</div>
                <div className="stat-value" style={{ color: '#34d399' }}>
                  {targetResult.required_annual_sequestration_target}
                </div>
                <div className="stat-unit">tCO2e / year</div>
              </div>

              <div className="summary-stat-box highlight">
                <div className="stat-label">Saplings to Plant</div>
                <div className="stat-value" style={{ color: '#a7f3d0' }}>
                  {treeResult.estimated_number_trees_required.toLocaleString()}
                </div>
                <div className="stat-unit">
                  ({treeResult.surviving_trees_at_maturity.toLocaleString()} mature)
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
