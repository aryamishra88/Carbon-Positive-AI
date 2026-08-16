"""Survey of India State Boundary Ingestion Engine.

Handles validation, coordinate transformation, geometry normalization,
disputed territory segregation, dry-run simulations, atomic database transactions,
and post-ingestion verification.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import geopandas as gpd
from geoalchemy2.shape import from_shape
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, engine
from app.models.state import State
from app.models.district import District
from app.models.administrative_dispute import AdministrativeDispute
from app.geo_data.validators import (
    validate_source_file_structure,
    validate_raw_geodataframe,
    validate_transformed_geometries,
)
from app.geo_data.transformers import (
    ensure_multipolygon,
    calculate_source_area_sq_km,
    reproject_to_wgs84,
)
from app.geo_data.mappings import resolve_state_record

logger = logging.getLogger("state_importer")
DEFAULT_REPORT_PATH = Path("data/india/administrative/state_import_report.json")


class StateImportManager:
    """Orchestrates validation, transformation, and ingestion of State boundaries."""

    def __init__(
        self,
        filepath: Union[str, Path],
        db_session: Optional[Session] = None,
        report_path: Optional[Path] = None,
    ):
        p = Path(filepath)
        if not p.exists():
            candidate = Path(__file__).resolve().parents[3] / filepath
            if candidate.exists():
                p = candidate
        self.filepath = p.resolve()
        self.db = db_session
        self.report_path = report_path or DEFAULT_REPORT_PATH
        self._owns_session = False

    def _get_session(self) -> Session:
        if self.db is None:
            if SessionLocal is None:
                raise RuntimeError("Database engine is not initialized.")
            self.db = SessionLocal()
            self._owns_session = True
        return self.db

    def close(self) -> None:
        if self._owns_session and self.db is not None:
            self.db.close()
            self.db = None

    def run_import(
        self,
        dry_run: bool = True,
        replace_sample_data: bool = False,
    ) -> Dict[str, Any]:
        """Executes state boundary inspection, validation, and optional database ingestion.

        Args:
            dry_run: If True, performs all transformations and simulations without committing.
            replace_sample_data: If True, deletes existing development sample state/district records.

        Returns:
            dict: Complete import report.
        """
        logger.info(f"Initiating state boundary import pipeline for: {self.filepath}")
        file_meta = validate_source_file_structure(self.filepath)

        # 1. Load Raw Shapefile in source CRS
        raw_gdf = gpd.read_file(self.filepath)
        validate_raw_geodataframe(raw_gdf)
        total_features = len(raw_gdf)
        source_crs_str = raw_gdf.crs.to_string() if raw_gdf.crs else "Unknown"

        # 2. Calculate source geographic areas before reprojection
        source_areas = [calculate_source_area_sq_km(g) for g in raw_gdf.geometry]

        # 3. Reproject to EPSG:4326
        gdf_4326 = reproject_to_wgs84(raw_gdf, target_epsg=4326)
        validation_res = validate_transformed_geometries(gdf_4326)

        # 4. Prepare ORM entities
        states_to_insert: List[State] = []
        disputes_to_insert: List[AdministrativeDispute] = []

        seen_codes = set()
        seen_objectids = set()
        seen_names = set()

        normal_state_names = []
        disputed_names = []
        state_codes = []
        ut_count = 0
        total_area_sq_km = 0.0

        for idx, row in gdf_4326.iterrows():
            oid = int(row["OBJECTID"])
            raw_name = str(row["STATE"])
            norm_name, code, is_ut, is_disputed = resolve_state_record(raw_name)

            area_sq_km = round(source_areas[idx], 2)
            total_area_sq_km += area_sq_km

            # Duplicate checks within input dataset
            if code in seen_codes:
                raise ValueError(f"Duplicate administrative code '{code}' detected in batch.")
            if oid in seen_objectids:
                raise ValueError(f"Duplicate source_objectid '{oid}' detected in batch.")
            if norm_name in seen_names:
                raise ValueError(f"Duplicate state name '{norm_name}' detected in batch.")

            seen_codes.add(code)
            seen_objectids.add(oid)
            seen_names.add(norm_name)

            # Normalize geometry to MultiPolygon
            multi_poly = ensure_multipolygon(row.geometry)
            # Convert Shapely MultiPolygon to GeoAlchemy2 WKB element with SRID 4326
            wkb_geom = from_shape(multi_poly, srid=4326)

            if is_disputed:
                disputed_names.append(norm_name)
                dispute_record = AdministrativeDispute(
                    source_objectid=oid,
                    name=norm_name,
                    code=code,
                    geometry=wkb_geom,
                    area_sq_km=area_sq_km,
                    source="Survey of India",
                )
                disputes_to_insert.append(dispute_record)
            else:
                normal_state_names.append(norm_name)
                state_codes.append(code)
                if is_ut:
                    ut_count += 1

                state_record = State(
                    name=norm_name,
                    code=code,
                    geometry=wkb_geom,
                    is_union_territory=is_ut,
                    is_disputed=False,
                    source_objectid=oid,
                    area_sq_km=area_sq_km,
                    source="Survey of India",
                )
                states_to_insert.append(state_record)

        # 5. Database Interaction
        session = self._get_session()
        deleted_sample_states = 0
        deleted_sample_districts = 0

        try:
            # Handle sample development data replacement
            sample_state = session.query(State).filter(State.code == "SAMPLE_DEV_ST").first()
            if sample_state:
                if replace_sample_data:
                    # Count dependent sample districts
                    sample_dists = session.query(District).filter(District.state_id == sample_state.id).all()
                    deleted_sample_districts = len(sample_dists)
                    deleted_sample_states = 1

                    logger.info(
                        f"[Sample Data Safety] Deletion preview: Removing development state '{sample_state.name}' (code: {sample_state.code}) "
                        f"and {deleted_sample_districts} dependent sample district(s)."
                    )
                    session.delete(sample_state)
                    session.flush()
                else:
                    logger.warning(
                        "[Sample Data Safety] Development sample record 'SAMPLE_DEV_ST' exists in database. "
                        "Pass --replace-sample-data to safely replace it."
                    )

            # Check database for existing conflicts (no silent upsert)
            existing_codes = set(
                r[0] for r in session.query(State.code).filter(State.code.in_(state_codes)).all()
            )
            existing_dispute_codes = set(
                r[0] for r in session.query(AdministrativeDispute.code).filter(AdministrativeDispute.code.in_(seen_codes)).all()
            )
            all_existing = existing_codes | existing_dispute_codes

            if all_existing:
                raise ValueError(
                    f"Conflict detected: The following administrative codes already exist in the database: {list(all_existing)}. "
                    "Aborting import under strict no-overwrite policy."
                )

            if dry_run:
                logger.info("[Dry Run] Simulation complete. No changes committed to database.")
                session.rollback()
                status_str = "dry_run_success"
            else:
                logger.info(f"Inserting {len(states_to_insert)} States and {len(disputes_to_insert)} Disputes...")
                session.add_all(states_to_insert)
                session.add_all(disputes_to_insert)
                session.commit()
                logger.info("[Success] State and dispute records committed successfully.")
                status_str = "import_success"

                # Run post-import database verification queries
                self._verify_database(session, expected_states=len(states_to_insert), expected_disputes=len(disputes_to_insert))

        except Exception as e:
            session.rollback()
            logger.error(f"Import transaction rolled back due to error: {e}")
            raise
        finally:
            self.close()

        # 6. Generate JSON Report
        report_data = {
            "status": status_str,
            "dry_run": dry_run,
            "source_file": file_meta["path"],
            "source_crs": source_crs_str,
            "target_crs": "EPSG:4326",
            "total_features": total_features,
            "normal_features": len(states_to_insert),
            "disputed_features": len(disputes_to_insert),
            "ut_count": ut_count,
            "total_area_sq_km": round(total_area_sq_km, 2),
            "deleted_sample_states": deleted_sample_states,
            "deleted_sample_districts": deleted_sample_districts,
            "null_geometry_count": validation_res["null_geometry_count"],
            "empty_geometry_count": validation_res["empty_geometry_count"],
            "invalid_geometry_count": validation_res["invalid_geometry_count"],
            "duplicate_count": 0,
            "normal_state_names": normal_state_names,
            "disputed_names": disputed_names,
            "state_codes": state_codes,
            "bounding_box_wgs84": validation_res["bounding_box_wgs84"],
        }

        self.report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.report_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2)

        return report_data

    @staticmethod
    def _verify_database(session: Session, expected_states: int, expected_disputes: int) -> None:
        """Executes automated post-import database verification queries."""
        state_count = session.query(State).filter(State.source == "Survey of India").count()
        dispute_count = session.query(AdministrativeDispute).count()

        if state_count != expected_states:
            raise RuntimeError(f"Verification mismatch: Expected {expected_states} states, found {state_count}.")
        if dispute_count != expected_disputes:
            raise RuntimeError(f"Verification mismatch: Expected {expected_disputes} disputes, found {dispute_count}.")

        # PostGIS Geometry checks
        state_geom_check = session.execute(
            text(
                "SELECT COUNT(*) FROM states WHERE ST_SRID(geometry) != 4326 "
                "OR GeometryType(geometry) != 'MULTIPOLYGON' OR ST_IsValid(geometry) = false "
                "OR ST_IsEmpty(geometry) = true OR geometry IS NULL;"
            )
        ).scalar()
        if state_geom_check != 0:
            raise RuntimeError(f"PostGIS validation failed: Found {state_geom_check} invalid state geometry records.")

        dispute_geom_check = session.execute(
            text(
                "SELECT COUNT(*) FROM administrative_disputes WHERE ST_SRID(geometry) != 4326 "
                "OR GeometryType(geometry) != 'MULTIPOLYGON' OR ST_IsValid(geometry) = false "
                "OR ST_IsEmpty(geometry) = true OR geometry IS NULL;"
            )
        ).scalar()
        if dispute_geom_check != 0:
            raise RuntimeError(f"PostGIS validation failed: Found {dispute_geom_check} invalid dispute geometry records.")

        logger.info("[Verification OK] All PostGIS SRID 4326, MultiPolygon, and topological validity checks passed.")
