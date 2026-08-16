"""Validation and integrity verification module for Survey of India datasets.

Validates schema columns, CRS definition, geometry topology, nulls, empties,
and geographic extent bounds without modifying source geometries.
"""

from pathlib import Path
from typing import Dict, Any, List, Union
import geopandas as gpd
import shapely

REQUIRED_COLUMNS = {"OBJECTID", "STATE", "geometry"}

# Reasonable geographic envelope for India validation (lon: 67 to 99, lat: 5 to 38)
INDIA_VALIDATION_ENVELOPE = {
    "min_lon": 67.0,
    "max_lon": 99.0,
    "min_lat": 5.0,
    "max_lat": 38.0,
}


def validate_source_file_structure(filepath: Union[str, Path]) -> Dict[str, Any]:
    """Validates that the source dataset file exists, has required sidecars, and can be read.

    Args:
        filepath: Path to the target shapefile.

    Returns:
        dict: File metadata.

    Raises:
        FileNotFoundError: If the main file or critical shapefile sidecars are missing.
    """
    path = Path(filepath)
    if not path.exists():
        # Try resolving relative to workspace root if currently in backend
        candidate = Path(__file__).resolve().parents[3] / filepath
        if candidate.exists():
            path = candidate
        else:
            raise FileNotFoundError(f"Source geospatial file does not exist: {path.resolve()}")

    path = path.resolve()

    # For shapefiles, verify core sidecars
    if path.suffix.lower() == ".shp":
        required_sidecars = [".dbf", ".shx", ".prj"]
        for sidecar_ext in required_sidecars:
            sidecar_path = path.with_suffix(sidecar_ext)
            if not sidecar_path.exists():
                raise FileNotFoundError(
                    f"Required Shapefile sidecar missing: {sidecar_path.name} for {path.name}"
                )

    return {
        "path": str(path),
        "filename": path.name,
        "size_bytes": path.stat().st_size,
    }


def validate_raw_geodataframe(gdf: gpd.GeoDataFrame) -> None:
    """Validates that the loaded raw GeoDataFrame has required columns and explicit CRS.

    Args:
        gdf: Loaded raw GeoDataFrame.

    Raises:
        ValueError: If columns or CRS are missing.
    """
    missing_cols = REQUIRED_COLUMNS - set(gdf.columns)
    if missing_cols:
        raise ValueError(
            f"Dataset is missing required columns: {missing_cols}. Found columns: {list(gdf.columns)}"
        )

    if gdf.crs is None:
        raise ValueError(
            "Dataset has no CRS defined in source. Import rejected under strict no-guessing policy."
        )


def validate_transformed_geometries(gdf_4326: gpd.GeoDataFrame) -> Dict[str, Any]:
    """Validates reprojected geometries for nulls, empties, topological validity, and India bounds.

    Args:
        gdf_4326: Transformed GeoDataFrame in EPSG:4326.

    Returns:
        dict: Validation results.

    Raises:
        ValueError: If null, empty, invalid geometries, or out-of-bounds coordinates are detected.
    """
    total = len(gdf_4326)
    null_count = int(gdf_4326.geometry.isna().sum())
    empty_count = int(gdf_4326.geometry.is_empty.sum())

    if null_count > 0:
        raise ValueError(f"Encountered {null_count} null geometries in transformed dataset.")

    if empty_count > 0:
        raise ValueError(f"Encountered {empty_count} empty geometries in transformed dataset.")

    # Topological validity check
    invalid_records = []
    for idx, geom in gdf_4326.geometry.items():
        if not shapely.is_valid(geom):
            reason = shapely.is_valid_reason(geom)
            invalid_records.append((idx, reason))

    if invalid_records:
        error_details = "; ".join(f"Row {r[0]}: {r[1]}" for r in invalid_records[:5])
        raise ValueError(
            f"Encountered {len(invalid_records)} invalid geometries. Details: {error_details}"
        )

    # Geographic bounding box envelope validation
    total_bounds = gdf_4326.total_bounds  # [minx, miny, maxx, maxy] = [min_lon, min_lat, max_lon, max_lat]
    min_lon, min_lat, max_lon, max_lat = total_bounds

    env = INDIA_VALIDATION_ENVELOPE
    if (
        min_lon < env["min_lon"] - 2.0
        or max_lon > env["max_lon"] + 2.0
        or min_lat < env["min_lat"] - 2.0
        or max_lat > env["max_lat"] + 2.0
    ):
        raise ValueError(
            f"Transformed coordinates [{min_lon:.2f}, {min_lat:.2f}, {max_lon:.2f}, {max_lat:.2f}] "
            f"exceed expected India geographic bounds [{env['min_lon']}, {env['min_lat']}, {env['max_lon']}, {env['max_lat']}]."
        )

    return {
        "total_features": total,
        "null_geometry_count": null_count,
        "empty_geometry_count": empty_count,
        "invalid_geometry_count": len(invalid_records),
        "bounding_box_wgs84": {
            "min_lon": float(min_lon),
            "min_lat": float(min_lat),
            "max_lon": float(max_lon),
            "max_lat": float(max_lat),
        },
        "is_valid": True,
    }
