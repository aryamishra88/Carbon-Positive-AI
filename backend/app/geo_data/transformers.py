"""Geospatial transformation and normalization module.

Strict Guiding Rules:
- Reproject strictly via GeoPandas / PyProj without guessing or set_crs() assignment.
- Ensure all Polygon geometries are promoted to MultiPolygon for PostGIS consistency.
- Never simplify geometries.
- Never reduce vertex counts.
- Never buffer or alter geographic boundaries.
- Calculate geographic area from source projected CRS (metres) before reprojection.
"""

from typing import Union
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.base import BaseGeometry


def ensure_multipolygon(geometry: BaseGeometry) -> MultiPolygon:
    """Normalizes any valid Polygon geometry to a MultiPolygon.

    Args:
        geometry: Shapely Polygon or MultiPolygon object.

    Returns:
        MultiPolygon: Normalized MultiPolygon geometry without altering boundary vertices.

    Raises:
        ValueError: If geometry is None or an unsupported geometric type.
    """
    if geometry is None:
        raise ValueError("Cannot normalize a None geometry to MultiPolygon.")

    if isinstance(geometry, MultiPolygon):
        return geometry

    if isinstance(geometry, Polygon):
        return MultiPolygon([geometry])

    raise ValueError(
        f"Unsupported geometry type '{geometry.geom_type}' encountered. "
        f"Only Polygon and MultiPolygon are valid for administrative state boundaries."
    )


def calculate_source_area_sq_km(projected_geom: BaseGeometry) -> float:
    """Calculates geographic area in square kilometres from source projected CRS (metres).

    Args:
        projected_geom: Shapely geometry in source projected CRS (LCC_WGS84 meters).

    Returns:
        float: Area in square kilometres (m^2 / 1,000,000).
    """
    if projected_geom is None or projected_geom.is_empty:
        return 0.0
    return float(projected_geom.area / 1_000_000.0)


def reproject_to_wgs84(gdf: gpd.GeoDataFrame, target_epsg: int = 4326) -> gpd.GeoDataFrame:
    """Reprojects a GeoDataFrame from its source CRS to EPSG:4326 (WGS 84).

    Args:
        gdf: Input GeoDataFrame with an explicitly defined source CRS.
        target_epsg: Target EPSG code (default: 4326).

    Returns:
        GeoDataFrame: Reprojected GeoDataFrame in EPSG:4326 coordinates.

    Raises:
        ValueError: If source CRS is missing or transformation fails.
    """
    if gdf.crs is None:
        raise ValueError("Source dataset has no CRS defined. Cannot reproject without explicit source CRS.")

    # Explicit reprojection via GeoPandas / PyProj
    transformed_gdf = gdf.to_crs(epsg=target_epsg)

    # Verify target CRS
    if transformed_gdf.crs is None or transformed_gdf.crs.to_epsg() != target_epsg:
        raise ValueError(
            f"Reprojection verification failed: Expected EPSG:{target_epsg}, got {transformed_gdf.crs}"
        )

    return transformed_gdf
