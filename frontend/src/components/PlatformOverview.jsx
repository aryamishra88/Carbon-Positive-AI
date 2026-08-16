import React from 'react';
import { Map, Trees, Cpu, Database, Compass, BarChart3, CheckCircle, Clock } from 'lucide-react';

export default function PlatformOverview() {
  const pillars = [
    {
      icon: <Map size={24} />,
      title: 'India-Scale Geo-Spatial Grid',
      desc: 'Hierarchical boundary mapping from national agro-climatic zones down to district and watershed units ready for PostGIS spatial indexing and vector querying.',
    },
    {
      icon: <Trees size={24} />,
      title: 'Ecological & Species Taxonomy',
      desc: 'Modular taxonomy storage designed for native Indian tree species, localized silvicultural growth profiles, and biodiverse afforestation parameters.',
    },
    {
      icon: <Cpu size={24} />,
      title: 'Decision Support Architecture',
      desc: 'Decoupled machine learning and analytical service pipelines structured for multi-criteria site suitability and allometric carbon sequestration modeling.',
    },
    {
      icon: <Database size={24} />,
      title: 'PostgreSQL + PostGIS Foundation',
      desc: 'Spatial schema scaffolding with GeoAlchemy2 ORM integration to execute high-throughput spatial intersections, elevation, and soil layer overlays.',
    },
    {
      icon: <Compass size={24} />,
      title: 'Leaflet Mapping Readiness',
      desc: 'Frontend architecture prepared for interactive layer controls, vector polygon drawing, administrative drill-downs, and raster heatmaps.',
    },
    {
      icon: <BarChart3 size={24} />,
      title: 'Auditable Carbon Calculations',
      desc: 'Engineered for scientific traceability with strict adherence to national forest inventory standards, peer-reviewed allometry, and verification protocols.',
    },
  ];

  const milestones = [
    {
      id: 'M1',
      title: 'Milestone 1: Clean Foundation',
      desc: 'FastAPI backend, React + Vite frontend, PostGIS-ready schemas, and organized Geo/ML layout.',
      completed: true,
    },
    {
      id: 'M2',
      title: 'Milestone 2: Spatial Layers & PostGIS',
      desc: 'PostgreSQL + PostGIS database provisioning, India administrative boundaries ingestion, and Leaflet vector map.',
      completed: false,
    },
    {
      id: 'M3',
      title: 'Milestone 3: Agro-Climatic & Native Species',
      desc: 'Species suitability matrix, soil and climate layer synthesis, and regional recommendation models.',
      completed: false,
    },
    {
      id: 'M4',
      title: 'Milestone 4: Remote Sensing & Site Selection',
      desc: 'Degraded land classification, multispectral indices (NDVI/NDWI), and afforestation polygon selection.',
      completed: false,
    },
  ];

  return (
    <section id="overview" style={{ padding: '20px 0 60px' }}>
      <div className="container">
        <h2 className="section-title">Core Architectural Pillars</h2>
        <p className="section-subtitle">
          Engineered as a modular, scalable foundation for spatial data engineering, ecological modeling, and decision intelligence.
        </p>

        <div className="grid-3">
          {pillars.map((pillar, index) => (
            <div key={index} className="glass-panel feature-card">
              <div className="feature-icon-wrapper">{pillar.icon}</div>
              <h3 className="feature-card-title">{pillar.title}</h3>
              <p className="feature-card-desc">{pillar.desc}</p>
            </div>
          ))}
        </div>

        {/* Milestone Tracker */}
        <div id="roadmap" className="glass-panel roadmap-banner">
          <div className="roadmap-header">
            <div>
              <h3 style={{ fontSize: '1.4rem', color: '#ffffff', marginBottom: '6px' }}>
                Engineering Roadmap
              </h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
                Phased execution plan for CarbonPositive AI decision support engine.
              </p>
            </div>
            <div className="brand-badge">
              <span>Phase 1 Active</span>
            </div>
          </div>

          <div className="roadmap-pills">
            {milestones.map((m) => (
              <div
                key={m.id}
                className={`roadmap-pill ${m.completed ? 'completed' : ''}`}
              >
                <div className="pill-status" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  {m.completed ? (
                    <>
                      <CheckCircle size={14} color="#34d399" />
                      <span>{m.id} • INITIALIZED</span>
                    </>
                  ) : (
                    <>
                      <Clock size={14} color="#64748b" />
                      <span style={{ color: '#94a3b8' }}>{m.id} • UPCOMING</span>
                    </>
                  )}
                </div>
                <div className="pill-title">{m.title}</div>
                <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '6px', lineHeight: 1.5 }}>
                  {m.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
