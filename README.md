# CarbonPositive AI

> **India-scale intelligent geo-spatial decision support platform for carbon-neutral and carbon-positive afforestation.**

CarbonPositive AI is designed to empower environmental planners, state forest departments, conservation bodies, and carbon project developers with data-driven insights to plan, model, monitor, and scale afforestation and ecological restoration across India.

---

## 🏛️ Project Architecture

```
CarbonPositiveAI/
├── frontend/             # React + Vite web dashboard
│   ├── src/              # Application components, views, styles, and state
│   ├── package.json      # Node dependencies and scripts
│   └── vite.config.js    # Vite configuration & backend API proxy
│
├── backend/              # FastAPI Python backend service
│   ├── app/
│   │   ├── main.py       # FastAPI application entrypoint & middleware
│   │   ├── api/          # API route definitions and versioned endpoints
│   │   ├── services/     # Business logic, spatial computations, orchestrators
│   │   ├── models/       # Database ORM models (PostgreSQL + PostGIS)
│   │   ├── schemas/      # Pydantic validation and serialization schemas
│   │   ├── core/         # Settings, database configuration, security
│   │   └── utils/        # Helper functions, formatters, spatial utilities
│   ├── requirements.txt  # Python backend dependencies
│   └── README.md         # Backend architecture & developer documentation
│
├── data/                 # Raw and standardized geo-spatial datasets (gitignored)
│   ├── india/            # Administrative boundaries, agro-climatic zones, states
│   ├── species/          # Native tree species taxonomy and growth rates
│   ├── climate/          # Precipitation, temperature, evapotranspiration layers
│   ├── soil/             # Soil organic carbon, texture, pH, depth grids
│   ├── landuse/          # LULC rasters, wasteland classifications, degradation maps
│   └── satellite/        # Remote sensing imagery pipelines (Sentinel-2, Landsat)
│
├── ml/                   # Machine learning models, pipelines, and notebooks
│   ├── models/           # Trained model weights and exported inference graphs
│   ├── datasets/         # Preprocessed training, validation, and test splits
│   └── notebooks/        # Exploratory data analysis (EDA) and experimental notebooks
│
├── docs/                 # System documentation, design specifications, and architecture
└── README.md             # Top-level project guide
```

---

## 🚀 Quickstart Guide

### Prerequisites
- **Python**: 3.10+ (Python 3.11/3.12 recommended)
- **Node.js**: 18.0+ & npm

---

### 1. Backend Setup (FastAPI)

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Verify health endpoint:
   - **Health Check**: [http://localhost:8000/api/health](http://localhost:8000/api/health)
   - **Interactive Swagger Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **ReDoc API Spec**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### 2. Frontend Setup (React + Vite)

1. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install frontend dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open the application in your browser:
   - **Dashboard**: [http://localhost:5173](http://localhost:5173)

---

## 🚀 Cloud Deployment

### 1. Render Blueprint (Single-Click)
Deploy the full stack (FastAPI Backend + React Frontend + PostgreSQL with PostGIS) to [Render](https://render.com) using the included [`render.yaml`](render.yaml):
- In Render Dashboard, click **New +** -> **Blueprint** -> Select repository `aryamishra88/Carbon-Positive-AI` -> Click **Apply**.

### 2. Docker & Docker Compose
```bash
docker compose up -d --build
```
For detailed steps, see the [Deployment Guide](docs/DEPLOYMENT.md).

---

## 🧭 Milestone Roadmap

- [x] **Milestone 1: Project Foundation**
  - Clean modular full-stack scaffolding
  - FastAPI health check endpoint (`GET /api/health`)
  - Modern, responsive React + Vite landing dashboard
  - Geo-spatial & ML directory layout
- [ ] **Milestone 2: Spatial Database & Administrative Boundaries**
  - PostgreSQL + PostGIS setup
  - India state and district boundary ingestion
  - Interactive Leaflet vector layer rendering
- [ ] **Milestone 3: Agro-Climatic & Native Species Engine**
  - Species suitability modeling
  - Soil & climate matrix integration
- [ ] **Milestone 4: Remote Sensing & Afforestation Site Selection**
  - Satellite index analysis (NDVI, NDWI)
  - Degraded land identification
- [ ] **Milestone 5: Biomass & Carbon Sequestration Modeling**
  - Allometric equation calculators
  - Long-term carbon accumulation forecasting
