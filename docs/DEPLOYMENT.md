# CarbonPositive AI — Production Deployment Guide

This guide details how to deploy CarbonPositive AI across cloud platforms, with a focus on **Render Blueprints (Single-Click)** and **Docker Containerization**.

---

## Option 1: Render Blueprint (Recommended — Single-Click)

The repository includes a root [`render.yaml`](../render.yaml) specification that automatically provisions:
1. **Managed PostgreSQL Database** (`carbonpositive-db`) with PostGIS support.
2. **FastAPI Python Web Service** (`carbonpositive-backend`) running Uvicorn + Alembic migrations.
3. **React + Vite Static Site** (`carbonpositive-frontend`) on Render's global CDN.

### Step-by-Step Instructions

1. **Sign in to Render**:
   - Go to [dashboard.render.com](https://dashboard.render.com/) and log in (or sign up with your GitHub account).

2. **Create New Blueprint**:
   - Click the **"New +"** button in the top navigation bar.
   - Select **"Blueprint"** (or go to [dashboard.render.com/blueprints/new](https://dashboard.render.com/blueprints/new)).

3. **Connect your GitHub Repository**:
   - Select `aryamishra88/Carbon-Positive-AI` from your connected repositories.
   - Branch: `main`

4. **Review and Launch**:
   - Render will detect [`render.yaml`](../render.yaml) and display the plan:
     - `carbonpositive-db` (PostgreSQL)
     - `carbonpositive-backend` (Web Service)
     - `carbonpositive-frontend` (Static Site)
   - Click **"Apply"**.

5. **Deployment Progress**:
   - Render will create the database, run Alembic database migrations (`alembic upgrade head`), build the frontend, and deploy both services.
   - Your frontend will be live at: `https://carbonpositive-frontend.onrender.com`
   - Your backend will be live at: `https://carbonpositive-backend.onrender.com`
   - Swagger API docs: `https://carbonpositive-backend.onrender.com/docs`

---

## Option 2: Docker & Docker Compose (Self-Hosted / VPS / AWS / GCP)

For hosting on any Linux Virtual Machine (e.g. AWS EC2, DigitalOcean Droplet, Hetzner, GCP Compute Engine):

### Prerequisites
- Docker Engine 24+ & Docker Compose v2+

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/aryamishra88/Carbon-Positive-AI.git
cd Carbon-Positive-AI

# 2. Build and launch all services in detached mode
docker compose up -d --build

# 3. Check service health
docker compose ps
curl http://localhost:8000/api/health
```

### Endpoints
- **Frontend App**: `http://<your-server-ip>` (Port 80)
- **FastAPI API**: `http://<your-server-ip>:8000` (Port 8000)
- **FastAPI Docs**: `http://<your-server-ip>:8000/docs`
- **PostGIS DB**: `localhost:5432`

---

## Environment Variables Reference

| Variable | Scope | Description | Default / Example |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | Backend | PostgreSQL connection string | `postgresql+psycopg://user:pass@host:5432/dbname` |
| `ALLOWED_ORIGINS` | Backend | Comma-separated CORS allowed origins | `*` or `https://carbonpositive-frontend.onrender.com` |
| `PYTHON_VERSION` | Backend | Python runtime version | `3.11.9` |
| `VITE_API_BASE_URL` | Frontend | Backend API domain URL | `https://carbonpositive-backend.onrender.com` |

---

## Database Seeding (Optional)

To seed development & sample administrative boundary / species data into your deployed PostgreSQL database:

```bash
# From within the backend environment:
python backend/app/database/seed.py
```
