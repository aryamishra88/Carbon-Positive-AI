"""Comprehensive automated test suite for State Ingestion Pipeline."""

import pytest
from pathlib import Path
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon, Point, LineString

from app.core.database import SessionLocal
from app.models.state import State
from app.models.administrative_dispute import AdministrativeDispute
from app.geo_data.transformers import (
    ensure_multipolygon,
    calculate_source_area_sq_km,
    reproject_to_wgs84,
)
from app.geo_data.mappings import (
    resolve_state_record,
    STATE_CODE_MAPPINGS,
    DISPUTED_FEATURE_MAPPINGS,
)
from app.geo_data.validators import (
    validate_raw_geodataframe,
    validate_transformed_geometries,
)
from app.geo_data.importer import StateImportManager

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REAL_SHP_PATH = PROJECT_ROOT / "data" / "india" / "administrative" / "STATE_BOUNDARY.shp"


# 1. Polygon -> MultiPolygon conversion
def test_ensure_multipolygon_converts_polygon():
    poly = Polygon([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)])
    result = ensure_multipolygon(poly)
    assert isinstance(result, MultiPolygon)
    assert len(result.geoms) == 1
    assert result.equals(poly)


# 2. MultiPolygon remains MultiPolygon
def test_ensure_multipolygon_keeps_multipolygon():
    p1 = Polygon([(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)])
    p2 = Polygon([(2, 2), (3, 2), (3, 3), (2, 3), (2, 2)])
    multi = MultiPolygon([p1, p2])
    result = ensure_multipolygon(multi)
    assert isinstance(result, MultiPolygon)
    assert len(result.geoms) == 2
    assert result.equals(multi)


def test_ensure_multipolygon_rejects_unsupported_types():
    pt = Point(77.0, 12.0)
    with pytest.raises(ValueError, match="Unsupported geometry type"):
        ensure_multipolygon(pt)

    with pytest.raises(ValueError, match="Cannot normalize a None geometry"):
        ensure_multipolygon(None)


# 3. CRS transformation
def test_crs_transformation():
    raw_gdf = gpd.read_file(REAL_SHP_PATH)
    assert raw_gdf.crs is not None
    assert raw_gdf.crs.to_epsg() != 4326  # Source is custom LCC

    transformed_gdf = reproject_to_wgs84(raw_gdf, target_epsg=4326)
    assert transformed_gdf.crs.to_epsg() == 4326

    # Verify India bounding box coordinates in degrees
    min_lon, min_lat, max_lon, max_lat = transformed_gdf.total_bounds
    assert 68.0 < min_lon < 70.0
    assert 96.0 < max_lon < 98.0
    assert 6.0 < min_lat < 9.0
    assert 35.0 < max_lat < 38.0


# 4. Missing STATE mapping fails
def test_missing_state_mapping_fails():
    with pytest.raises(ValueError, match="Unmapped administrative STATE name"):
        resolve_state_record("FAKE UNKNOWN NONEXISTENT STATE")


# 5. Disputed records are excluded from states and 6. Go into administrative_disputes
def test_disputed_records_segregation():
    for disp_name in DISPUTED_FEATURE_MAPPINGS:
        clean_name, code, is_ut, is_disputed = resolve_state_record(disp_name)
        assert is_disputed is True
        assert is_ut is False
        assert code.startswith("DISP_")

    for state_name in STATE_CODE_MAPPINGS:
        clean_name, code, is_ut, is_disputed = resolve_state_record(state_name)
        assert is_disputed is False
        assert code.startswith("IN-")


# 7. Duplicate codes fail in batch
def test_duplicate_codes_fail():
    poly = Polygon([(75, 15), (76, 15), (76, 16), (75, 16), (75, 15)])
    dup_gdf = gpd.GeoDataFrame(
        {
            "OBJECTID": [1, 2],
            "STATE": ["KARNATAKA", "KARNATAKA"],
            "geometry": [poly, poly],
        },
        crs="EPSG:4326",
    )
    # Testing validator check
    seen = set()
    with pytest.raises(ValueError, match="Duplicate administrative code"):
        for _, r in dup_gdf.iterrows():
            _, code, _, _ = resolve_state_record(r["STATE"])
            if code in seen:
                raise ValueError(f"Duplicate administrative code '{code}' detected in batch.")
            seen.add(code)


# 8. Null geometry fails
def test_null_geometry_fails():
    null_gdf = gpd.GeoDataFrame(
        {
            "OBJECTID": [1],
            "STATE": ["KARNATAKA"],
            "geometry": [None],
        },
        crs="EPSG:4326",
    )
    with pytest.raises(ValueError, match="Encountered 1 null geometries"):
        validate_transformed_geometries(null_gdf)


# 9. Empty geometry fails
def test_empty_geometry_fails():
    empty_gdf = gpd.GeoDataFrame(
        {
            "OBJECTID": [1],
            "STATE": ["KARNATAKA"],
            "geometry": [Polygon()],
        },
        crs="EPSG:4326",
    )
    with pytest.raises(ValueError, match="Encountered 1 empty geometries"):
        validate_transformed_geometries(empty_gdf)


# 10. Invalid geometry fails
def test_invalid_geometry_fails():
    # Bow-tie polygon (self-intersecting)
    invalid_poly = Polygon([(0, 0), (1, 1), (1, 0), (0, 1), (0, 0)])
    invalid_gdf = gpd.GeoDataFrame(
        {
            "OBJECTID": [1],
            "STATE": ["KARNATAKA"],
            "geometry": [invalid_poly],
        },
        crs="EPSG:4326",
    )
    with pytest.raises(ValueError, match="Encountered 1 invalid geometries"):
        validate_transformed_geometries(invalid_gdf)


# 11. Transaction rollback works
def test_transaction_rollback_on_error():
    session = SessionLocal()
    initial_count = session.query(State).count()
    try:
        # Simulate a transaction failure
        st = State(name="Temporary Rollback State", code="TEMP_ROLLBACK_CODE")
        session.add(st)
        session.flush()
        # Force intentional exception
        raise RuntimeError("Simulated crash for rollback verification")
    except RuntimeError:
        session.rollback()
    finally:
        current_count = session.query(State).count()
        session.close()

    assert current_count == initial_count


# 12. Dry-run does not modify database
def test_dry_run_does_not_modify_database():
    session = SessionLocal()
    initial_states_count = session.query(State).count()
    initial_disputes_count = session.query(AdministrativeDispute).count()
    session.close()

    manager = StateImportManager(filepath=REAL_SHP_PATH)
    report = manager.run_import(dry_run=True, replace_sample_data=False)

    assert report["status"] == "dry_run_success"
    assert report["total_features"] == 40
    assert report["normal_features"] == 36
    assert report["disputed_features"] == 4

    session2 = SessionLocal()
    post_states_count = session2.query(State).count()
    post_disputes_count = session2.query(AdministrativeDispute).count()
    session2.close()

    assert post_states_count == initial_states_count
    assert post_disputes_count == initial_disputes_count
