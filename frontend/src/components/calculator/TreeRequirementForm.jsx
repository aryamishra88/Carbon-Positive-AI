import React, { useState, useEffect } from 'react';
import { Trees, Sprout, HeartHandshake, HelpCircle, Info, Calculator } from 'lucide-react';

export default function TreeRequirementForm({
  initialTarget = 6.0,
  onTreesCalculated,
  treeResult,
}) {
  const [target, setTarget] = useState(initialTarget);
  const [sequestrationPerTree, setSequestrationPerTree] = useState(22.0); // kg/year
  const [survivalRate, setSurvivalRate] = useState(0.75); // 75%
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (initialTarget && initialTarget > 0) {
      setTarget(initialTarget);
    }
  }, [initialTarget]);

  const handleCalculateTrees = async (
    targetVal = target,
    seqVal = sequestrationPerTree,
    survVal = survivalRate
  ) => {
    setLoading(true);
    setError(null);

    const payload = {
      carbon_target: Math.max(0.01, parseFloat(targetVal) || 0.01),
      estimated_annual_sequestration_per_tree: Math.max(1.0, parseFloat(seqVal) || 1.0),
      expected_survival_rate: Math.min(1.0, Math.max(0.05, parseFloat(survVal) || 0.05)),
    };

    try {
      let res;
      try {
        res = await fetch('/api/trees/calculate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      } catch (err) {
        res = await fetch('http://localhost:8000/api/trees/calculate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
      }

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || 'Failed to calculate trees required');
      }

      const data = await res.json();
      if (onTreesCalculated) {
        onTreesCalculated(data);
      }
    } catch (err) {
      console.error(err);
      setError(err.message || 'Error communicating with trees calculation endpoint');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="calculator-subgrid">
      {/* Tree Parameters Form Column */}
      <div className="calc-card glass-panel">
        <div className="calc-header">
          <div className="calc-badge">Step 3</div>
          <h3 className="calc-title">Afforestation Density & Tree Estimator</h3>
          <p className="calc-desc">
            Calculate the number of saplings to plant based on native tree sequestration assumptions and field survival rates.
          </p>
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleCalculateTrees();
          }}
          className="calc-form"
        >
          {/* Carbon Target Input */}
          <div className="form-group">
            <label className="form-label" htmlFor="carbon_target_input">
              <Trees size={14} color="#34d399" />
              Annual Sequestration Target (tCO2e / year)
            </label>
            <input
              id="carbon_target_input"
              type="number"
              min="0.01"
              step="any"
              value={target}
              onChange={(e) => setTarget(parseFloat(e.target.value) || 0)}
              className="form-input"
              required
            />
            <span className="input-helper">
              {initialTarget
                ? 'Derived from Step 2 ambition target'
                : 'Target metric tons of CO2e to sequester annually'}
            </span>
          </div>

          {/* Sequestration per tree */}
          <div className="form-group">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <label className="form-label" htmlFor="sequestration_per_tree_input">
                <Sprout size={14} color="#a7f3d0" />
                Sequestration Rate per Tree (kg CO2e / yr)
              </label>
              <span className="slider-value-display">{sequestrationPerTree} kg/yr</span>
            </div>
            <input
              id="sequestration_per_tree_input"
              type="range"
              min="10"
              max="45"
              step="1"
              value={sequestrationPerTree}
              onChange={(e) => setSequestrationPerTree(parseFloat(e.target.value))}
              className="form-range"
            />
            <span className="input-helper">
              Assumes representative mature native Indian species (e.g., Neem, Peepal, Teak, Banyan: 15–35 kg/yr)
            </span>
          </div>

          {/* Expected Survival Rate */}
          <div className="form-group">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <label className="form-label" htmlFor="survival_rate_input">
                <HeartHandshake size={14} color="#f43f5e" />
                Expected Sapling Survival Rate (%)
              </label>
              <span className="slider-value-display" style={{ color: '#38bdf8' }}>
                {Math.round(survivalRate * 100)}%
              </span>
            </div>
            <input
              id="survival_rate_input"
              type="range"
              min="0.40"
              max="0.95"
              step="0.05"
              value={survivalRate}
              onChange={(e) => setSurvivalRate(parseFloat(e.target.value))}
              className="form-range"
            />
            <span className="input-helper">
              Accounts for early sapling mortality, drought, and maintenance protocols (typically 70–85%)
            </span>
          </div>

          {error && <div className="error-banner">{error}</div>}

          <div className="form-actions">
            <button
              type="submit"
              disabled={loading}
              className="btn btn-primary"
              style={{ width: '100%' }}
            >
              <Calculator size={16} />
              {loading ? 'Estimating Trees...' : 'Compute Tree Planting Target'}
            </button>
          </div>
        </form>
      </div>

      {/* Tree Results Output Column */}
      <div className="calc-card glass-panel results-card">
        <div className="results-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Trees size={18} color="#34d399" />
            <h4 style={{ fontSize: '1.1rem', color: '#ffffff' }}>Planting Target</h4>
          </div>
          <span className="status-tag">POST /api/trees/calculate</span>
        </div>

        {treeResult ? (
          <div className="results-content">
            <div className="total-highlight">
              <div className="total-label">Estimated Trees to Plant</div>
              <div className="total-value" style={{ color: '#34d399' }}>
                {treeResult.estimated_number_trees_required.toLocaleString()}{' '}
                <span className="total-unit">saplings</span>
              </div>
              <div className="total-subtext">
                Target Sequestration: <strong>{treeResult.carbon_target} tCO2e / year</strong>
              </div>
            </div>

            <div className="breakdown-grid" style={{ gridTemplateColumns: 'repeat(2, 1fr)' }}>
              <div className="breakdown-item">
                <div className="item-header">
                  <span>Effective per Planted Sapling</span>
                </div>
                <div className="item-val">
                  {treeResult.effective_sequestration_per_planted_tree} kg
                </div>
                <div className="item-pct">
                  {(treeResult.effective_sequestration_per_planted_tree_tco2e).toFixed(4)} tCO2e/yr
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <span>Expected Mature Trees</span>
                </div>
                <div className="item-val" style={{ color: '#a7f3d0' }}>
                  {treeResult.surviving_trees_at_maturity.toLocaleString()}
                </div>
                <div className="item-pct">
                  {Math.round(treeResult.expected_survival_rate * 100)}% survival
                </div>
              </div>
            </div>

            <div className="info-summary-card">
              <p className="info-summary-text">{treeResult.assumptions_note}</p>
            </div>

            <div className="disclaimer-box">
              <Info size={14} style={{ flexShrink: 0, marginTop: '2px' }} />
              <span>
                Field tree survivability and actual sequestration rates vary significantly by soil, microclimate, species mix, and irrigation regimes.
              </span>
            </div>
          </div>
        ) : (
          <div className="empty-results-prompt">
            <Trees size={36} color="var(--text-muted)" />
            <p>Click "Compute Tree Planting Target" to evaluate required sapling counts and survival buffers.</p>
          </div>
        )}
      </div>
    </div>
  );
}
