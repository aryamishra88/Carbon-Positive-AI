# CarbonPositive AI — System Architecture & Design Specification

## Overview

**CarbonPositive AI** is an intelligent geo-spatial decision support platform designed to optimize afforestation initiatives across India. By systematically synthesizing environmental variables (climate, soil physical and chemical parameters, native ecological zones, land degradation indices, and remote sensing telemetry), the platform guides sustainable ecological restoration.

---

## High-Level Architecture

```
+-------------------------------------------------------------+
|                     Client Application                      |
|             (React 18 + Vite + Leaflet Mapping)             |
+------------------------------+------------------------------+
                               | REST API (JSON / GeoJSON)
                               v
+-------------------------------------------------------------+
|                     FastAPI Backend Layer                   |
|  - API Routing & Middleware (CORS, Rate Limiting)           |
|  - Geo-spatial Query Services & Coordinate Transformations  |
|  - Species Suitability Engines & Carbon Estimation Services |
+------------------------------+------------------------------+
                               |
            +------------------+------------------+
            |                                     |
            v                                     v
+-----------------------+             +-----------------------+
|  PostgreSQL + PostGIS |             |      ML & Spatial     |
|   Spatial Database    |             |       Pipelines       |
| - Boundary Polygons   |             | - Raster Processing   |
| - Soil / Climate Grids|             | - Species Classifier  |
| - Species Taxonomy    |             | - Sequestration Models|
+-----------------------+             +-----------------------+
```

---

## Directory Organization & Boundaries

### 1. `backend/`
- **`app/main.py`**: Initializes the FastAPI app, registers middleware, includes API routers, and defines global lifecycle handlers.
- **`app/core/`**: Application configuration using `pydantic-settings` to load `.env` parameters, database connections, and security settings.
- **`app/api/`**: Versioned API endpoints (e.g. `v1/`). Health checks, spatial queries, and species recommendation endpoints reside here.
- **`app/services/`**: Business logic cleanly separated from HTTP route handlers.
- **`app/models/`**: SQLAlchemy models with GeoAlchemy2 spatial columns (`Geometry(Polygon, 4326)`).
- **`app/schemas/`**: Pydantic input and output serialization schemas.
- **`app/utils/`**: Helper utilities for spatial calculations, coordinate conversions, and format parsers.

### 2. `frontend/`
- **`src/`**: Modern React code organized into reusable UI components, geospatial map overlays, dashboard controls, and API client hooks.
- **`vite.config.js`**: Includes proxy settings to seamlessly route `/api` traffic during local development to `http://localhost:8000`.

### 3. `data/`
- Structured repository for raw and preprocessed data sources:
  - `india/`: Admin boundaries, watershed basins, eco-regions.
  - `species/`: Silvicultural data, endemic classifications, growth curves.
  - `climate/`: Historical precipitation, temperature extremes, aridity indices.
  - `soil/`: Texture, organic carbon content, bulk density, depth.
  - `landuse/`: Land Use / Land Cover classifications.
  - `satellite/`: Preprocessed Sentinel and Landsat bands.

### 4. `ml/`
- `models/`: Trained model binaries and weights.
- `datasets/`: Feature-engineered spatial tabular datasets and vector samples.
- `notebooks/`: Reproducible Jupyter notebooks for research, data validation, and model evaluation.

---

## Technical Standards & Guiding Principles

1. **Scientific Rigor**: No mock inferences or fabricated ecological metrics. All scientific calculations must reference established allometric literature or national forest inventories.
2. **Modular Decoupling**: Frontend UI, REST API, spatial database, and ML workflows are loosely coupled to allow independent scaling and deployment.
3. **Geo-spatial Interoperability**: Standardized on EPSG:4326 (WGS 84) for API interchange and GeoJSON specifications.
