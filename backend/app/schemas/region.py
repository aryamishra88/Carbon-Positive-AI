from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class Centroid(BaseModel):
    """Geographic point coordinate."""

    lat: float = Field(..., description="Latitude coordinate", example=12.9716)
    lon: float = Field(..., description="Longitude coordinate", example=77.5946)


class StateSummary(BaseModel):
    """Summary of an administrative state/territory."""

    id: str = Field(..., description="State identifier code (e.g. KA, MH)", example="KA")
    name: str = Field(..., description="State official name", example="Karnataka")
    code: str = Field(..., description="Short state code", example="KA")
    capital: str = Field(..., description="Capital city", example="Bengaluru")
    region_zone: Optional[str] = Field(None, description="Geographic zone/region")
    area_sq_km: Optional[float] = Field(None, description="Total geographical area in square kilometers")
    centroid: Centroid = Field(..., description="Geographic centroid coordinates")
    district_count: int = Field(default=0, description="Number of sample/registered districts")


class DistrictSummary(BaseModel):
    """Summary of an administrative district."""

    id: str = Field(..., description="District identifier (e.g. KA_BLR)", example="KA_BLR")
    name: str = Field(..., description="District official name", example="Bengaluru Urban")
    state_id: str = Field(..., description="Parent state identifier", example="KA")
    state_name: str = Field(..., description="Parent state name", example="Karnataka")
    headquarters: Optional[str] = Field(None, description="District administrative headquarters")
    area_sq_km: Optional[float] = Field(None, description="Geographical area in square kilometers", example=2196.0)
    agro_climatic_zone: Optional[str] = Field(
        None, description="Agro-climatic and ecological classification"
    )
    centroid: Centroid = Field(..., description="District centroid coordinates")


class DistrictDetail(BaseModel):
    """Detailed view of an administrative district with spatial metadata."""

    id: str = Field(..., description="District identifier", example="KA_BLR")
    name: str = Field(..., description="District name", example="Bengaluru Urban")
    state_id: str = Field(..., description="State ID", example="KA")
    state_name: str = Field(..., description="State name", example="Karnataka")
    headquarters: Optional[str] = Field(None, description="District headquarters")
    area_sq_km: Optional[float] = Field(None, description="Area in sq km")
    agro_climatic_zone: Optional[str] = Field(None, description="Agro-climatic zone")
    elevation_m: Optional[float] = Field(None, description="Average elevation in meters")
    dominant_soil: Optional[str] = Field(None, description="Dominant soil classification")
    centroid: Centroid = Field(..., description="Centroid coordinate")
    geometry: Optional[Dict[str, Any]] = Field(
        None, description="GeoJSON geometry object for vector rendering"
    )
    dataset_scope: str = Field(
        default="Development prototype sample. Not official statutory national survey data.",
        description="Dataset provenance and scope notice",
    )
