"""CarbonPositive AI — Geospatial Data Processing & Dataset Inspection Package.

This package provides offline dataset inspection, topological validation, and
schema diagnostics for vector and raster files.

Guiding Principles:
- Never guess or invent CRS projections.
- Never silently convert or repair geometries.
- Never modify or overwrite source data files.
- Never fabricate missing administrative or biological data.
"""

from pathlib import Path
from typing import Dict, Any, Union

from geo_data.loaders import (
    detect_file_type,
    get_file_metadata,
    load_vector_dataset,
    load_raster_metadata,
)
from geo_data.geometry import profile_geometries
from geo_data.validators import validate_vector_dataset, extract_crs_info


def inspect_geospatial_file(
    filepath: Union[str, Path], sample_size: int = 5
) -> Dict[str, Any]:
    """Performs a comprehensive inspection of a geospatial file (vector or raster).

    Args:
        filepath: Path to the target file.
        sample_size: Number of sample records to extract for vector datasets.

    Returns:
        dict: Complete structural, geometric, and topological inspection report.
    """
    path = Path(filepath).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Geospatial file not found: {path}")

    file_type = detect_file_type(path)

    if file_type == "vector":
        return inspect_vector_file(path, sample_size=sample_size)
    elif file_type == "raster":
        return inspect_raster_file(path)
    else:
        # Generic file inspection fallback
        meta = get_file_metadata(path)
        meta["file_type"] = "unknown"
        meta["error"] = "Unsupported geospatial format."
        return meta


def inspect_vector_file(
    filepath: Union[str, Path], sample_size: int = 5
) -> Dict[str, Any]:
    """Inspects a vector dataset (Shapefile, GeoJSON, GeoPackage, etc.)."""
    gdf, file_meta = load_vector_dataset(filepath)

    geom_profile = profile_geometries(gdf)
    validation_report = validate_vector_dataset(gdf)

    # Extract sample records (excluding geometry to keep dictionary lightweight)
    non_geom_cols = [col for col in gdf.columns if col != "geometry"]
    sample_df = gdf[non_geom_cols].head(sample_size)
    sample_records = sample_df.to_dict(orient="records")

    return {
        "file_type": "vector",
        "file_metadata": file_meta,
        "features_count": len(gdf),
        "columns": validation_report["columns"],
        "crs": validation_report["crs"],
        "geometry_profile": geom_profile,
        "bounding_box": geom_profile["bounding_box"],
        "null_geometry_count": validation_report["null_geometry_count"],
        "empty_geometry_count": validation_report["empty_geometry_count"],
        "invalid_geometry_count": validation_report["invalid_geometry_count"],
        "is_topologically_valid": validation_report["is_topologically_valid"],
        "invalid_reasons": validation_report["invalid_reasons"],
        "sample_invalid_indices": validation_report["sample_invalid_indices"],
        "administrative_fields": validation_report["administrative_fields"],
        "sample_records": sample_records,
    }


def inspect_raster_file(filepath: Union[str, Path]) -> Dict[str, Any]:
    """Inspects a raster dataset (GeoTIFF, NetCDF, etc.)."""
    raster_meta = load_raster_metadata(filepath)
    return {
        "file_type": "raster",
        "file_metadata": {
            "absolute_path": raster_meta["absolute_path"],
            "filename": raster_meta["filename"],
            "extension": raster_meta["extension"],
            "size_bytes": raster_meta["size_bytes"],
            "size_human": raster_meta["size_human"],
            "format": raster_meta["format"],
        },
        "width": raster_meta["width"],
        "height": raster_meta["height"],
        "band_count": raster_meta["band_count"],
        "crs": raster_meta["crs"],
        "crs_wkt": raster_meta["crs_wkt"],
        "is_projected": raster_meta["is_projected"],
        "is_geographic": raster_meta["is_geographic"],
        "pixel_size": raster_meta["pixel_size"],
        "bounds": raster_meta["bounds"],
        "nodata": raster_meta["nodata"],
        "data_types": raster_meta["data_types"],
        "color_interpretations": raster_meta["color_interpretations"],
    }


__all__ = [
    "inspect_geospatial_file",
    "inspect_vector_file",
    "inspect_raster_file",
    "detect_file_type",
]
