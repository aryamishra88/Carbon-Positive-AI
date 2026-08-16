import React, { useState } from 'react';
import {
  Zap,
  Flame,
  Car,
  Truck,
  Users,
  PlusCircle,
  Calculator,
  RotateCcw,
  Sparkles,
  PieChart,
  Info,
  ChevronRight,
} from 'lucide-react';

const PRESETS = {
  household: {
    name: 'Urban Household',
    desc: 'Family of 4 in a metro apartment',
    electricity: 3600,
    lpg: 170,
    petrol: 5000,
    diesel: 0,
    population: 4,
    additional: 0.2,
  },
  institution: {
    name: 'College / Tech Campus',
    desc: 'Mid-sized facility (150 occupants)',
    electricity: 48000,
    lpg: 1200,
    petrol: 15000,
    diesel: 12000,
    population: 150,
    additional: 4.5,
  },
  panchayat: {
    name: 'Gram Panchayat Unit',
    desc: 'Rural community cluster (500 residents)',
    electricity: 22000,
    lpg: 3500,
    petrol: 8000,
    diesel: 18000,
    population: 500,
    additional: 2.0,
  },
};

export default function CarbonFootprintForm({ onCalculated, footprintResult }) {
  const [formData, setFormData] = useState({
    electricity_kwh_year: 3600,
    lpg_kg_year: 170,
    petrol_km_year: 5000,
    diesel_km_year: 1500,
    population: 4,
    additional_emissions: 0.2,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const applyPreset = (key) => {
    const p = PRESETS[key];
    if (!p) return;
    setFormData({
      electricity_kwh_year: p.electricity,
      lpg_kg_year: p.lpg,
      petrol_km_year: p.petrol,
      diesel_km_year: p.diesel,
      population: p.population,
      additional_emissions: p.additional,
    });
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'population' ? Math.max(1, parseInt(value) || 1) : Math.max(0, parseFloat(value) || 0),
    }));
  };

  const handleCalculate = async (e) => {
    if (e) e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      let res;
      try {
        res = await fetch('/api/carbon/calculate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData),
        });
      } catch (err) {
        res = await fetch('http://localhost:8000/api/carbon/calculate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData),
        });
      }

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || 'Failed to calculate emissions');
      }

      const data = await res.json();
      if (onCalculated) {
        onCalculated(data);
      }
    } catch (err) {
      console.error(err);
      setError(err.message || 'Error communicating with backend service');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="calculator-subgrid">
      {/* Input Form Column */}
      <div className="calc-card glass-panel">
        <div className="calc-header">
          <div className="calc-badge">Step 1</div>
          <h3 className="calc-title">Annual Carbon Footprint Estimator</h3>
          <p className="calc-desc">
            Quantify baseline greenhouse gas emissions across energy, cooking fuel, transport, and municipal solid waste.
          </p>
        </div>

        {/* Preset Quick Selectors */}
        <div className="presets-bar">
          <span className="preset-label">Quick Scenarios:</span>
          {Object.entries(PRESETS).map(([key, p]) => (
            <button
              key={key}
              type="button"
              onClick={() => applyPreset(key)}
              className="preset-pill"
              title={p.desc}
            >
              <Sparkles size={12} />
              {p.name}
            </button>
          ))}
        </div>

        <form onSubmit={handleCalculate} className="calc-form">
          <div className="form-row-2">
            <div className="form-group">
              <label className="form-label" htmlFor="electricity_kwh_year">
                <Zap size={14} color="#f59e0b" />
                Electricity (kWh / year)
              </label>
              <input
                id="electricity_kwh_year"
                type="number"
                min="0"
                step="10"
                name="electricity_kwh_year"
                value={formData.electricity_kwh_year}
                onChange={handleChange}
                className="form-input"
                required
              />
              <span className="input-helper">Indian grid baseline ~0.82 kg CO2e/kWh</span>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="lpg_kg_year">
                <Flame size={14} color="#ef4444" />
                LPG Cooking Fuel (kg / year)
              </label>
              <input
                id="lpg_kg_year"
                type="number"
                min="0"
                step="5"
                name="lpg_kg_year"
                value={formData.lpg_kg_year}
                onChange={handleChange}
                className="form-input"
                required
              />
              <span className="input-helper">1 standard cylinder = 14.2 kg LPG</span>
            </div>
          </div>

          <div className="form-row-2">
            <div className="form-group">
              <label className="form-label" htmlFor="petrol_km_year">
                <Car size={14} color="#38bdf8" />
                Petrol Travel (km / year)
              </label>
              <input
                id="petrol_km_year"
                type="number"
                min="0"
                step="100"
                name="petrol_km_year"
                value={formData.petrol_km_year}
                onChange={handleChange}
                className="form-input"
                required
              />
              <span className="input-helper">Two-wheelers & petrol passenger cars</span>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="diesel_km_year">
                <Truck size={14} color="#a855f7" />
                Diesel Travel (km / year)
              </label>
              <input
                id="diesel_km_year"
                type="number"
                min="0"
                step="100"
                name="diesel_km_year"
                value={formData.diesel_km_year}
                onChange={handleChange}
                className="form-input"
                required
              />
              <span className="input-helper">SUVs, utility vans, and diesel transit</span>
            </div>
          </div>

          <div className="form-row-2">
            <div className="form-group">
              <label className="form-label" htmlFor="population">
                <Users size={14} color="#10b981" />
                Population / Residents
              </label>
              <input
                id="population"
                type="number"
                min="1"
                step="1"
                name="population"
                value={formData.population}
                onChange={handleChange}
                className="form-input"
                required
              />
              <span className="input-helper">Calculates MSW waste emissions</span>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="additional_emissions">
                <PlusCircle size={14} color="#94a3b8" />
                Additional Emissions (tCO2e)
              </label>
              <input
                id="additional_emissions"
                type="number"
                min="0"
                step="any"
                name="additional_emissions"
                value={formData.additional_emissions}
                onChange={handleChange}
                className="form-input"
              />
              <span className="input-helper">Flights, freight, generator fuel, etc.</span>
            </div>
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
              {loading ? 'Computing Emissions...' : 'Calculate Carbon Footprint'}
            </button>
          </div>
        </form>
      </div>

      {/* Output Results Column */}
      <div className="calc-card glass-panel results-card">
        <div className="results-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <PieChart size={18} color="#34d399" />
            <h4 style={{ fontSize: '1.1rem', color: '#ffffff' }}>Emissions Summary</h4>
          </div>
          <span className="status-tag">POST /api/carbon/calculate</span>
        </div>

        {footprintResult ? (
          <div className="results-content">
            <div className="total-highlight">
              <div className="total-label">Total Estimated Annual Emissions</div>
              <div className="total-value">
                {footprintResult.total_estimated_emissions}{' '}
                <span className="total-unit">tCO2e / yr</span>
              </div>
              <div className="total-subtext">
                Metric tons of Carbon Dioxide equivalent per year
              </div>
            </div>

            {/* Category Cards Grid */}
            <div className="breakdown-grid">
              <div className="breakdown-item">
                <div className="item-header">
                  <Zap size={14} color="#f59e0b" />
                  <span>Electricity</span>
                </div>
                <div className="item-val">{footprintResult.electricity_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.electricity || 0}%
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <Flame size={14} color="#ef4444" />
                  <span>LPG Fuel</span>
                </div>
                <div className="item-val">{footprintResult.lpg_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.lpg || 0}%
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <Car size={14} color="#38bdf8" />
                  <span>Petrol Travel</span>
                </div>
                <div className="item-val">{footprintResult.petrol_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.petrol || 0}%
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <Truck size={14} color="#a855f7" />
                  <span>Diesel Travel</span>
                </div>
                <div className="item-val">{footprintResult.diesel_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.diesel || 0}%
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <Users size={14} color="#10b981" />
                  <span>Waste (MSW)</span>
                </div>
                <div className="item-val">{footprintResult.waste_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.waste || 0}%
                </div>
              </div>

              <div className="breakdown-item">
                <div className="item-header">
                  <PlusCircle size={14} color="#94a3b8" />
                  <span>Additional</span>
                </div>
                <div className="item-val">{footprintResult.additional_emissions} tCO2e</div>
                <div className="item-pct">
                  {footprintResult.breakdown_percentages?.additional || 0}%
                </div>
              </div>
            </div>

            {/* Proportion Bar */}
            <div className="ratio-bar-container">
              <div className="ratio-bar-labels">
                <span>Emissions Share</span>
                <span>100%</span>
              </div>
              <div className="ratio-bar">
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.electricity || 0}%`,
                    backgroundColor: '#f59e0b',
                  }}
                  title={`Electricity: ${footprintResult.breakdown_percentages?.electricity}%`}
                />
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.lpg || 0}%`,
                    backgroundColor: '#ef4444',
                  }}
                  title={`LPG: ${footprintResult.breakdown_percentages?.lpg}%`}
                />
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.petrol || 0}%`,
                    backgroundColor: '#38bdf8',
                  }}
                  title={`Petrol: ${footprintResult.breakdown_percentages?.petrol}%`}
                />
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.diesel || 0}%`,
                    backgroundColor: '#a855f7',
                  }}
                  title={`Diesel: ${footprintResult.breakdown_percentages?.diesel}%`}
                />
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.waste || 0}%`,
                    backgroundColor: '#10b981',
                  }}
                  title={`Waste: ${footprintResult.breakdown_percentages?.waste}%`}
                />
                <div
                  style={{
                    width: `${footprintResult.breakdown_percentages?.additional || 0}%`,
                    backgroundColor: '#64748b',
                  }}
                  title={`Additional: ${footprintResult.breakdown_percentages?.additional}%`}
                />
              </div>
            </div>

            <div className="disclaimer-box">
              <Info size={14} style={{ flexShrink: 0, marginTop: '2px' }} />
              <span>{footprintResult.disclaimer}</span>
            </div>
          </div>
        ) : (
          <div className="empty-results-prompt">
            <Calculator size={36} color="var(--text-muted)" />
            <p>Enter your consumption parameters and click "Calculate Carbon Footprint" to view detailed analytics.</p>
          </div>
        )}
      </div>
    </div>
  );
}
