"""CarbonPositive AI — Geospatial Ingestion and Data Processing Core."""

from app.geo_data.mappings import (
    STATE_CODE_MAPPINGS,
    DISPUTED_FEATURE_MAPPINGS,
    UNION_TERRITORIES,
    normalize_name,
    resolve_state_record,
)
from app.geo_data.transformers import (
    ensure_multipolygon,
    calculate_source_area_sq_km,
    reproject_to_wgs84,
)
from app.geo_data.validators import (
    validate_source_file_structure,
    validate_raw_geodataframe,
    validate_transformed_geometries,
)
from app.geo_data.importer import StateImportManager

__all__ = [
    "STATE_CODE_MAPPINGS",
    "DISPUTED_FEATURE_MAPPINGS",
    "UNION_TERRITORIES",
    "normalize_name",
    "resolve_state_record",
    "ensure_multipolygon",
    "calculate_source_area_sq_km",
    "reproject_to_wgs84",
    "validate_source_file_structure",
    "validate_raw_geodataframe",
    "validate_transformed_geometries",
    "StateImportManager",
]
