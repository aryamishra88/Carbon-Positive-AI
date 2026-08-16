"""Geometry profiling module for vector geospatial datasets.

Analyzes geometry types, coordinate bounds, dimensionality, and vertex metrics
strictly without altering or repairing geometry objects.
"""

from typing import Dict, Any, List
import geopandas as gpd
import shapely


def profile_geometries(gdf: gpd.GeoDataFrame) -> Dict[str, Any]:
    """Profiles the geometric properties of a GeoDataFrame.

    Args:
        gdf: Input GeoDataFrame.

    Returns:
        dict: Detailed geometry diagnostics including types, bounds, and dimensionality.
    """
    geom_col = gdf.geometry
    total_features = len(gdf)

    if geom_col is None or total_features == 0:
        return {
            "has_geometry_column": False,
            "geometry_types": {},
            "bounds": None,
            "is_mixed": False,
            "has_z": False,
        }

    # Count distinct geometry types (ignoring None)
    valid_geoms = geom_col.dropna()
    type_counts_raw = valid_geoms.geom_type.value_counts().to_dict()
    type_counts = {str(k): int(v) for k, v in type_counts_raw.items()}

    # Calculate percentages
    type_breakdown = {}
    for gtype, count in type_counts.items():
        pct = round((count / total_features) * 100, 2) if total_features > 0 else 0
        type_breakdown[gtype] = {
            "count": count,
            "percentage": pct,
        }

    # Check for mixed geometry collections
    is_mixed = len(type_counts) > 1

    # Bounding Box: [minx, miny, maxx, maxy]
    if len(valid_geoms) > 0:
        raw_bounds = gdf.total_bounds
        bounds_dict = {
            "minx": float(raw_bounds[0]),
            "miny": float(raw_bounds[1]),
            "maxx": float(raw_bounds[2]),
            "maxy": float(raw_bounds[3]),
        }
    else:
        bounds_dict = None

    # Check Z / 3D coordinates
    has_z = False
    if len(valid_geoms) > 0:
        first_valid = valid_geoms.iloc[0]
        has_z = bool(shapely.has_z(first_valid)) if first_valid else False

    # Vertex statistics (for polygons and linestrings)
    vertex_stats = None
    if len(valid_geoms) > 0 and any("Polygon" in t or "Line" in t for t in type_counts):
        num_coords = [shapely.get_num_coordinates(g) for g in valid_geoms if g is not None]
        if num_coords:
            vertex_stats = {
                "total_vertices": int(sum(num_coords)),
                "min_vertices_per_feature": int(min(num_coords)),
                "max_vertices_per_feature": int(max(num_coords)),
                "avg_vertices_per_feature": round(float(sum(num_coords) / len(num_coords)), 1),
            }

    return {
        "has_geometry_column": True,
        "geometry_type_breakdown": type_breakdown,
        "primary_geometry_type": max(type_counts, key=type_counts.get) if type_counts else "None",
        "is_mixed_geometry_types": is_mixed,
        "bounding_box": bounds_dict,
        "has_z_dimension": has_z,
        "vertex_statistics": vertex_stats,
    }
