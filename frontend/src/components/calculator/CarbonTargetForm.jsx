import React, { useState, useEffect } from 'react';
import { Target, ShieldCheck, TrendingUp, Award, ArrowRight, Info, CheckCircle2 } from 'lucide-react';

const TARGET_OPTIONS = [
  {
    id: 'neutral',
    name: 'Carbon Neutral',
    badge: '1.0x Net-Zero',
    multiplier: 1.0,
    icon: <ShieldCheck size={20} color="#38bdf8" />,
    desc: 'Match 100% of generated emissions through equivalent annual biological sequestration.',
    color: '#38bdf8',
  },
  {
    id: 'positive_20',
    name: 'Carbon Positive +20%',
    badge: '1.2x Surplus',
    multiplier: 1.2,
    icon: <TrendingUp size={20} color="#34d399" />,
    desc: 'Sequester 120% of emissions to generate an atmospheric carbon removal surplus.',
    color: '#34d399',
    recommended: true,
  },
  {
    id: 'positive_50',
    name: 'Carbon Positive +50%',
    badge: '1.5x High-Ambition',
    multiplier: 1.5,
    icon: <Award size={20} color="#a7f3d0" />,
    desc: 'High-impact ecological restoration removing 150% of annual emissions.',
    color: '#10b981',
  },
];

export default function CarbonTargetForm({ initialEmissions = 5.0, onTargetCalculated, targetResult }) {
  const [emissions, setEmissions] = useState(initialEmissions);
  const [selectedTarget, setSelectedTarget] = useState('positive_20');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Sync when parent initialEmissions changes
  useEffect(() => {
    if (initialEmissions && initialEmissions > 0) {
      setEmissions(initialEmissions);
    }
  }, [initialEmissions]);

  const handleCalculateTarget = async (targetTypeToUse = selectedTarget, emissionsToUse = emissions) => {
    setLoading(true);
    setError(null);

    const payload = {
      total_annual_emissions: Math.max(0.01, parseFloat(emissionsToUse) || 0.01),
      target_type: targetTypeToUse,
    };

    try {
      let res;
      try {
        res = await fetch('/api/carbon/target', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      } catch (err) {
        res = await fetch('http://localhost:8000/api/carbon/target', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      }

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || 'Failed to calculate target');
      }

      const data = await res.json();
      if (onTargetCalculated) {
        onTargetCalculated(data);
      }
    } catch (err) {
      console.error(err);
      setError(err.message || 'Error communicating with target endpoint');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOption = (targetId) => {
    setSelectedTarget(targetId);
    handleCalculateTarget(targetId, emissions);
  };

  return (
    <div className="calculator-subgrid">
      {/* Target Selection Column */}
      <div className="calc-card glass-panel">
        <div className="calc-header">
          <div className="calc-badge">Step 2</div>
          <h3 className="calc-title">Afforestation Ambition Target</h3>
          <p className="calc-desc">
            Define your ecological restoration ambition — from standard neutrality to high-ambition net-positive removal.
          </p>
        </div>

        <div className="form-group" style={{ marginBottom: '24px' }}>
          <label className="form-label" htmlFor="total_emissions_input">
            <Target size={14} color="#34d399" />
            Baseline Annual Emissions (tCO2e / year)
          </label>
          <div style={{ display: 'flex', gap: '10px' }}>
            <input
              id="total_emissions_input"
              type="number"
              min="0.01"
              step="any"
              value={emissions}
              onChange={(e) => {
                const val = parseFloat(e.target.value) || 0;
                setEmissions(val);
              }}
              className="form-input"
              required
            />
            <button
              type="button"
              onClick={() => handleCalculateTarget(selectedTarget, emissions)}
              className="btn btn-secondary"
              style={{ whiteSpace: 'nowrap' }}
            >
              Update
            </button>
          </div>
          <span className="input-helper">
            {initialEmissions
              ? 'Populated from Step 1 carbon footprint'
              : 'Enter total annual metric tons of CO2e'}
          </span>
        </div>

        <div className="target-cards-list">
          {TARGET_OPTIONS.map((opt) => {
            const isSelected = selectedTarget === opt.id;
            return (
              <div
                key={opt.id}
                onClick={() => handleSelectOption(opt.id)}
                className={`target-option-card ${isSelected ? 'selected' : ''}`}
                style={{
                  borderColor: isSelected ? opt.color : undefined,
                }}
              >
                <div className="target-option-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div className="target-icon-box">{opt.icon}</div>
                    <div>
                      <div className="target-opt-name">{opt.name}</div>
                      <div className="target-opt-badge">{opt.badge}</div>
                    </div>
                  </div>

                  <div className="target-radio">
                    {isSelected && <CheckCircle2 size={18} color={opt.color} />}
                  </div>
                </div>
                <p className="target-opt-desc">{opt.desc}</p>
              </div>
            );
          })}
        </div>

        {error && <div className="error-banner">{error}</div>}
      </div>

      {/* Target Results Summary Column */}
      <div className="calc-card glass-panel results-card">
        <div className="results-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Target size={18} color="#34d399" />
            <h4 style={{ fontSize: '1.1rem', color: '#ffffff' }}>Target Requirement</h4>
          </div>
          <span className="status-tag">POST /api/carbon/target</span>
        </div>

        {targetResult ? (
          <div className="results-content">
            <div className="total-highlight">
              <div className="total-label">Required Annual Sequestration</div>
              <div className="total-value" style={{ color: '#34d399' }}>
                {targetResult.required_annual_sequestration_target}{' '}
                <span className="total-unit">tCO2e / yr</span>
              </div>
              <div className="total-subtext">
                Target Multiplier: <strong>{targetResult.target_multiplier}x</strong> of baseline
              </div>
            </div>

            <div className="breakdown-grid" style={{ gridTemplateColumns: 'repeat(2, 1fr)' }}>
              <div className="breakdown-item">
                <div className="item-header">
                  <span>Baseline Emissions</span>
                </div>
                <div className="item-val">{targetResult.annual_emissions} tCO2e</div>
                <div className="item-pct">100% baseline</div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <span>Carbon Sequestration Gap</span>
                </div>
                <div className="item-val" style={{ color: '#34d399' }}>
                  {targetResult.carbon_gap} tCO2e
                </div>
                <div className="item-pct">{targetResult.target_multiplier * 100}% target</div>
              </div>
            </div>

            <div className="info-summary-card">
              <p className="info-summary-text">{targetResult.description}</p>
            </div>

            <div className="disclaimer-box">
              <Info size={14} style={{ flexShrink: 0, marginTop: '2px' }} />
              <span>
                Target Sequestration represents the annual atmospheric carbon drawdown required from afforestation parcels.
              </span>
            </div>
          </div>
        ) : (
          <div className="empty-results-prompt">
            <Target size={36} color="var(--text-muted)" />
            <p>Select a target ambition to calculate the annual sequestration gap.</p>
          </div>
        )}
      </div>
    </div>
  );
}
