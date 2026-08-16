# CarbonPositive AI — Backend Service

The backend layer for **CarbonPositive AI** is built with **Python FastAPI**, structured for high performance, modularity, and seamless integration with spatial databases (**PostgreSQL + PostGIS**).

---

## Directory Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI application initialization & middleware
│   ├── core/
│   │   ├── config.py        # Environment settings (Pydantic Settings)
│   │   └── database.py      # SQLAlchemy engine & PostGIS session setup
│   ├── api/
│   │   └── v1/
│   │       ├── router.py    # Route aggregator for API v1
│   │       └── endpoints/
│   │           └── health.py # Health check endpoint
│   ├── services/            # Business & geo-spatial computation logic
│   ├── models/              # SQLAlchemy / GeoAlchemy2 ORM models
│   ├── schemas/             # Pydantic validation schemas
│   └── utils/               # Coordinate helpers, spatial formatters
├── requirements.txt         # Backend Python dependencies
└── README.md
```

---

## Installation & Running

### 1. Environment Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Development Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Available API Endpoints (Milestone 1)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Root service metadata |
| `GET` | `/api/health` | System health check & status |
| `GET` | `/docs` | Interactive Swagger API documentation |
| `GET` | `/redoc` | ReDoc API specification |
