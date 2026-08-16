from typing import List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for system health response."""

    status: str = Field(..., description="System operational status", example="healthy")
    project: str = Field(..., description="Project name", example="CarbonPositive AI")


class DatabaseHealthResponse(BaseModel):
    """Schema for database health and PostGIS status response."""

    database: str = Field(..., description="Database connection status", example="connected")
    postgis: str = Field(..., description="PostGIS extension status", example="available")
    postgis_version: Optional[str] = Field(None, description="Installed PostGIS version string", example="3.6 USE_GEOS=1")
    tables: List[str] = Field(default_factory=list, description="Verified application tables in database")
