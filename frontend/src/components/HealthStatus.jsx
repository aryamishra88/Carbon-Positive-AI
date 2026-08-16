import React, { useState, useEffect } from 'react';
import { CheckCircle2, AlertCircle, RefreshCw, Server, Database } from 'lucide-react';

export default function HealthStatus() {
  const [healthData, setHealthData] = useState(null);
  const [dbData, setDbData] = useState(null);
  const [status, setStatus] = useState('checking'); // 'healthy' | 'checking' | 'offline'
  const [dbStatus, setDbStatus] = useState('checking'); // 'connected' | 'checking' | 'offline'
  const [latency, setLatency] = useState(null);
  const [lastChecked, setLastChecked] = useState(null);

  const checkHealth = async () => {
    setStatus('checking');
    setDbStatus('checking');
    const startTime = performance.now();
    try {
      // 1. Check API Health
      let res;
      try {
        res = await fetch('/api/health');
      } catch (err) {
        res = await fetch('http://localhost:8000/api/health');
      }

      const elapsed = Math.round(performance.now() - startTime);

      if (res.ok) {
        const data = await res.json();
        setHealthData(data);
        setStatus('healthy');
        setLatency(elapsed);
        setLastChecked(new Date().toLocaleTimeString());

        // 2. Check Database & PostGIS Health
        try {
          let dbRes;
          try {
            dbRes = await fetch('/api/health/db');
          } catch (e) {
            dbRes = await fetch('http://localhost:8000/api/health/db');
          }
          if (dbRes.ok) {
            const dbJson = await dbRes.json();
            setDbData(dbJson);
            setDbStatus('connected');
          } else {
            setDbStatus('offline');
          }
        } catch (dbErr) {
          console.warn('DB Health check failed:', dbErr);
          setDbStatus('offline');
        }
      } else {
        setStatus('offline');
        setDbStatus('offline');
        setLatency(null);
      }
    } catch (error) {
      console.warn('Backend connection check failed:', error);
      setStatus('offline');
      setDbStatus('offline');
      setLatency(null);
    }
  };

  useEffect(() => {
    checkHealth();
    // Periodic check every 15 seconds
    const interval = setInterval(checkHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="glass-panel health-card">
      <div className="health-info">
        <div className="health-icon-box">
          <Server size={22} />
        </div>
        <div>
          <div className="health-title">System & Database Status</div>
          <div className="health-endpoint">
            GET /api/health • GET /api/health/db
            {latency !== null && (
              <span style={{ marginLeft: '8px', color: 'var(--emerald-400)' }}>
                • {latency}ms
              </span>
            )}
            {lastChecked && (
              <span style={{ marginLeft: '8px', color: 'var(--text-muted)' }}>
                (checked {lastChecked})
              </span>
            )}
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
        {status === 'healthy' && (
          <div className="health-badge healthy" title="FastAPI backend service is operational">
            <CheckCircle2 size={14} />
            API HEALTHY
          </div>
        )}

        {dbStatus === 'connected' && (
          <div className="health-badge healthy" style={{ background: 'rgba(16, 185, 129, 0.15)', borderColor: 'rgba(16, 185, 129, 0.4)' }} title={`PostgreSQL 18 + PostGIS 3.6 Connected (${dbData?.tables?.length || 5} tables)`}>
            <Database size={14} />
            POSTGIS READY
          </div>
        )}

        {(status === 'checking' || dbStatus === 'checking') && (
          <div className="health-badge checking">
            <RefreshCw size={14} className="spin-animation" />
            CHECKING...
          </div>
        )}

        {status === 'offline' && (
          <div className="health-badge offline">
            <AlertCircle size={14} />
            BACKEND OFFLINE
          </div>
        )}

        <button
          onClick={checkHealth}
          className="btn btn-secondary"
          style={{ padding: '8px 12px', fontSize: '0.8rem' }}
          title="Re-check backend & database status"
          aria-label="Refresh status"
        >
          <RefreshCw size={14} />
        </button>
      </div>
    </div>
  );
}

