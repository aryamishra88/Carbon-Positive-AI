"""Validation and topological diagnostics module for geospatial datasets.

Reports topological errors, null geometries, CRS specifications, and administrative
fields without modifying or guessing missing data.
"""

from typing import Dict, Any, List, Optional
import geopandas as gpd
import shapely

ADMIN_KEYWORD_PATTERNS = [
    "state",
    "st_name",
    "statename",
    "st_code",
    "district",
    "dist_name",
    "dt_name",
    "districtname",
    "dt_code",
    "name",
    "code",
    "iso",
    "adm0",
    "adm1",
    "adm2",
    "zone",
    "region",
    "tehsil",
    "taluk",
    "block",
    "hq",
    "town",
    "city",
]


def validate_vector_dataset(gdf: gpd.GeoDataFrame) -> Dict[str, Any]:
    """Validates vector geometries, CRS integrity, and administrative schema fields.

    Args:
        gdf: Input GeoDataFrame to inspect.

    Returns:
        dict: Diagnostics for nulls, invalid geometries, CRS details, and candidate admin attributes.
    """
    total_features = len(gdf)
    geom_col = gdf.geometry

    # 1. Null / Missing Geometry Check
    null_mask = geom_col.isna() | geom_col.isnull()
    null_count = int(null_mask.sum())
    non_null_geoms = geom_col[~null_mask]

    # 2. Empty Geometry Check
    empty_count = 0
    if len(non_null_geoms) > 0:
        empty_count = int(non_null_geoms.is_empty.sum())

    # 3. Geometric Validity Check (shapely.is_valid & reasons)
    invalid_count = 0
    invalid_reasons: Dict[str, int] = {}
    invalid_feature_indices: List[int] = []

    if len(non_null_geoms) > 0:
        for idx, geom in non_null_geoms.items():
            if geom is not None and not shapely.is_valid(geom):
                invalid_count += 1
                reason = str(shapely.is_valid_reason(geom))
                # Group reason by general error message prefix
                reason_category = reason.split("[")[0].strip() if "[" in reason else reason
                invalid_reasons[reason_category] = invalid_reasons.get(reason_category, 0) + 1
                if len(invalid_feature_indices) < 10:
                    invalid_feature_indices.append(int(idx))

    # 4. CRS Extraction (Strict: Never guess or reproject)
    crs_info = extract_crs_info(gdf.crs)

    # 5. Column Schema & Administrative Fields Detection
    columns_info: List[Dict[str, Any]] = []
    admin_candidates: Dict[str, Dict[str, Any]] = {}

    for col in gdf.columns:
        if col == "geometry":
            continue
        dtype_str = str(gdf[col].dtype)
        null_count_col = int(gdf[col].isna().sum())

        try:
            nunique_col = int(gdf[col].nunique(dropna=True))
            unique_raw = gdf[col].dropna().unique()
        except TypeError:
            # Handle unhashable types (dicts, lists) in nested GeoJSON properties
            str_series = gdf[col].dropna().apply(lambda x: str(x) if x is not None else "")
            nunique_col = int(str_series.nunique())
            unique_raw = str_series.unique()

        col_meta = {
            "name": str(col),
            "dtype": dtype_str,
            "null_count": null_count_col,
            "unique_count": nunique_col,
        }
        columns_info.append(col_meta)

        # Check if column name matches administrative heuristics
        col_lower = str(col).lower()
        if any(keyword in col_lower for keyword in ADMIN_KEYWORD_PATTERNS):
            unique_samples = [str(x) for x in unique_raw[:10]]
            admin_candidates[str(col)] = {
                "dtype": dtype_str,
                "total_records": total_features,
                "unique_count": nunique_col,
                "null_count": null_count_col,
                "sample_values": unique_samples,
            }

    return {
        "total_features": total_features,
        "null_geometry_count": null_count,
        "empty_geometry_count": empty_count,
        "invalid_geometry_count": invalid_count,
        "is_topologically_valid": (invalid_count == 0 and null_count == 0),
        "invalid_reasons": invalid_reasons,
        "sample_invalid_indices": invalid_feature_indices,
        "crs": crs_info,
        "columns": columns_info,
        "administrative_fields": admin_candidates,
    }


def extract_crs_info(crs: Optional[Any]) -> Dict[str, Any]:
    """Extracts explicit CRS metadata without guessing or modifying.

    Args:
        crs: GeoPandas / PyProj CRS object or None.

    Returns:
        dict: Explicit projection metadata.
    """
    if crs is None:
        return {
            "defined": False,
            "epsg": None,
            "name": "MISSING / UNDEFINED (No CRS specified in dataset)",
            "is_projected": None,
            "is_geographic": None,
            "axis_units": "Unknown",
            "wkt": None,
        }

    try:
        epsg = crs.to_epsg()
    except Exception:
        epsg = None

    try:
        crs_name = crs.name or crs.to_string()
    except Exception:
        crs_name = str(crs)

    try:
        axis_units = crs.axis_info[0].unit_name if crs.axis_info else "Unknown"
    except Exception:
        axis_units = "Unknown"

    try:
        wkt = crs.to_wkt()
    except Exception:
        wkt = None

    return {
        "defined": True,
        "epsg": epsg,
        "name": crs_name,
        "is_projected": getattr(crs, "is_projected", None),
        "is_geographic": getattr(crs, "is_geographic", None),
        "axis_units": axis_units,
        "wkt": wkt,
        "to_string": crs.to_string(),
    }
