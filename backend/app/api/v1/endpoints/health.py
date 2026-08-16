from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text, inspect
from sqlalchemy.orm import Session
from app.schemas.health import HealthResponse, DatabaseHealthResponse
from app.core.database import get_db

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service Health Check",
    description="Returns the operational health and identity of the CarbonPositive AI service.",
    tags=["System"],
)
async def get_health() -> HealthResponse:
    """Returns the operational status of the service."""
    return HealthResponse(
        status="healthy",
        project="CarbonPositive AI",
    )


@router.get(
    "/health/db",
    response_model=DatabaseHealthResponse,
    summary="Database & PostGIS Health Check",
    description="Validates active PostgreSQL connectivity, PostGIS extension status, and tables.",
    tags=["System"],
)
async def get_db_health(db: Session = Depends(get_db)) -> DatabaseHealthResponse:
    """Returns the operational status of PostgreSQL and PostGIS."""
    try:
        # Check PostGIS extension version
        postgis_ver = db.execute(text("SELECT PostGIS_Version();")).scalar()

        # Query existing tables in public schema
        inspector = inspect(db.bind)
        table_names = sorted(inspector.get_table_names(schema="public"))

        return DatabaseHealthResponse(
            database="connected",
            postgis="available",
            postgis_version=postgis_ver,
            tables=table_names,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection error or PostGIS extension unavailable.",
        )
