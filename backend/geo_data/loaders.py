"""Geospatial data loader module for vector and raster files.

This module opens and reads geospatial files strictly in read-only mode.
It never modifies, repairs, reprojects, or converts source files.
"""

from pathlib import Path
from typing import Dict, Any, Tuple, Optional, Union
import geopandas as gpd
import rasterio

VECTOR_EXTENSIONS = {
    ".shp",
    ".geojson",
    ".json",
    ".gpkg",
    ".fgb",
    ".kml",
    ".gml",
    ".tab",
}

RASTER_EXTENSIONS = {
    ".tif",
    ".tiff",
    ".geotiff",
    ".nc",
    ".vrt",
    ".img",
    ".hdf",
    ".h5",
    ".asc",
    ".jp2",
}


def detect_file_type(filepath: Union[str, Path]) -> str:
    """Detects whether a file is a vector, raster, or unsupported geospatial format.

    Args:
        filepath: Path to the geospatial file.

    Returns:
        str: 'vector', 'raster', or 'unknown'
    """
    path = Path(filepath)
    suffix = path.suffix.lower()

    if suffix in VECTOR_EXTENSIONS:
        return "vector"
    if suffix in RASTER_EXTENSIONS:
        return "raster"

    # Fallback heuristic: try checking with rasterio or geopandas if extension is ambiguous
    try:
        with rasterio.open(str(path)) as src:
            return "raster"
    except Exception:
        pass

    try:
        _ = gpd.read_file(str(path), rows=1)
        return "vector"
    except Exception:
        pass

    return "unknown"


def get_file_metadata(filepath: Union[str, Path]) -> Dict[str, Any]:
    """Extracts basic operating system and filesystem metadata for a file.

    Args:
        filepath: Path to the target file.

    Returns:
        dict: File path, name, extension, size in bytes, and human-readable size.
    """
    path = Path(filepath).resolve()
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    size_bytes = path.stat().st_size
    if size_bytes < 1024:
        size_str = f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        size_str = f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        size_str = f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        size_str = f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

    return {
        "absolute_path": str(path),
        "filename": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": size_bytes,
        "size_human": size_str,
    }


def load_vector_dataset(filepath: Union[str, Path]) -> Tuple[gpd.GeoDataFrame, Dict[str, Any]]:
    """Loads a vector dataset in read-only mode using GeoPandas without modifying source data.

    Args:
        filepath: Path to the vector file (Shapefile, GeoJSON, GeoPackage, etc.).

    Returns:
        tuple: (GeoDataFrame, metadata_dict)
    """
    path = Path(filepath).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Vector file not found: {path}")

    # Read vector file into GeoPandas GeoDataFrame
    gdf = gpd.read_file(str(path))

    # Detect driver / format name
    ext = path.suffix.lower()
    format_names = {
        ".shp": "ESRI Shapefile",
        ".geojson": "GeoJSON",
        ".json": "GeoJSON / JSON",
        ".gpkg": "OGC GeoPackage",
        ".fgb": "FlatGeobuf",
        ".kml": "Keyhole Markup Language (KML)",
    }
    format_name = format_names.get(ext, f"Vector ({ext})")

    meta = get_file_metadata(path)
    meta["format"] = format_name

    return gdf, meta


def load_raster_metadata(filepath: Union[str, Path]) -> Dict[str, Any]:
    """Reads metadata from a raster dataset using Rasterio in read-only mode.

    Args:
        filepath: Path to the raster file (GeoTIFF, NetCDF, etc.).

    Returns:
        dict: Complete raster structure and georeferencing metadata.
    """
    path = Path(filepath).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Raster file not found: {path}")

    meta = get_file_metadata(path)

    with rasterio.open(str(path)) as src:
        meta["format"] = src.driver
        meta["width"] = src.width
        meta["height"] = src.height
        meta["band_count"] = src.count
        meta["crs"] = src.crs.to_string() if src.crs else None
        meta["crs_wkt"] = src.crs.to_wkt() if src.crs else None
        meta["is_projected"] = src.crs.is_projected if src.crs else None
        meta["is_geographic"] = src.crs.is_geographic if src.crs else None

        # Pixel size / resolution
        res_x, res_y = src.res
        meta["pixel_size"] = {
            "x_resolution": res_x,
            "y_resolution": res_y,
            "transform": list(src.transform),
        }

        # Bounding box
        bounds = src.bounds
        meta["bounds"] = {
            "minx": bounds.left,
            "miny": bounds.bottom,
            "maxx": bounds.right,
            "maxy": bounds.top,
        }

        # Band-specific properties
        meta["nodata"] = src.nodatavals
        meta["data_types"] = src.dtypes
        meta["color_interpretations"] = [ci.name for ci in src.colorinterp]

    return meta
