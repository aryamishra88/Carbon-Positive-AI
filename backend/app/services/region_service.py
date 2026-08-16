import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional

from app.schemas.region import (
    Centroid,
    StateSummary,
    DistrictSummary,
    DistrictDetail,
)


class GeoJSONRegionProvider:
    """GeoJSON File-based Data Provider for Administrative Boundaries.

    Designed with a decoupled provider pattern so this can be seamlessly swapped
    or extended with PostgreSQL/PostGIS database queries in subsequent milestones.
    """

    def __init__(self, data_dir: Optional[Path] = None):
        if data_dir is None:
            # Locate root /data/india directory relative to current backend module
            current_file = Path(__file__).resolve()
            # backend/app/services/region_service.py -> backend -> CarbonPositiveAI -> data/india
            self.data_dir = current_file.parents[3] / "data" / "india"
        else:
            self.data_dir = data_dir

        self.states_file = self.data_dir / "sample_states.geojson"
        self.districts_file = self.data_dir / "sample_districts.geojson"

        self._states_cache: Optional[Dict[str, Any]] = None
        self._districts_cache: Optional[Dict[str, Any]] = None

    def _load_states_geojson(self) -> Dict[str, Any]:
        if self._states_cache is None:
            if not self.states_file.exists():
                raise FileNotFoundError(f"Sample states GeoJSON not found at: {self.states_file}")
            with open(self.states_file, "r", encoding="utf-8") as f:
                self._states_cache = json.load(f)
        return self._states_cache

    def _load_districts_geojson(self) -> Dict[str, Any]:
        if self._districts_cache is None:
            if not self.districts_file.exists():
                raise FileNotFoundError(f"Sample districts GeoJSON not found at: {self.districts_file}")
            with open(self.districts_file, "r", encoding="utf-8") as f:
                self._districts_cache = json.load(f)
        return self._districts_cache

    def get_states_geojson(self) -> Dict[str, Any]:
        """Returns the full States GeoJSON FeatureCollection."""
        return self._load_states_geojson()

    def get_districts_geojson(self, state_id: Optional[str] = None) -> Dict[str, Any]:
        """Returns Districts GeoJSON FeatureCollection, optionally filtered by state."""
        full_geojson = self._load_districts_geojson()
        if not state_id:
            return full_geojson

        state_id_clean = state_id.strip().upper()
        filtered_features = [
            f
            for f in full_geojson.get("features", [])
            if f.get("properties", {}).get("state_id", "").upper() == state_id_clean
        ]

        return {
            "type": "FeatureCollection",
            "metadata": full_geojson.get("metadata", {}),
            "features": filtered_features,
        }

    def list_states(self) -> List[StateSummary]:
        """Lists all states with district counts and metadata."""
        states_geojson = self._load_states_geojson()
        districts_geojson = self._load_districts_geojson()

        # Count districts per state
        district_counts: Dict[str, int] = {}
        for df in districts_geojson.get("features", []):
            st = df.get("properties", {}).get("state_id", "").upper()
            district_counts[st] = district_counts.get(st, 0) + 1

        results: List[StateSummary] = []
        for feature in states_geojson.get("features", []):
            props = feature.get("properties", {})
            st_id = props.get("id") or props.get("code")
            centroid_data = props.get("centroid", {"lat": 20.5937, "lon": 78.9629})

            results.append(
                StateSummary(
                    id=st_id,
                    name=props.get("name", "Unknown State"),
                    code=props.get("code", st_id),
                    capital=props.get("capital", ""),
                    region_zone=props.get("region_zone"),
                    area_sq_km=props.get("area_sq_km"),
                    centroid=Centroid(**centroid_data),
                    district_count=district_counts.get(st_id.upper(), 0),
                )
            )

        return results

    def list_districts_by_state(self, state_id: str) -> List[DistrictSummary]:
        """Lists all districts belonging to a specific state."""
        districts_geojson = self._load_districts_geojson()
        state_id_clean = state_id.strip().upper()

        results: List[DistrictSummary] = []
        for feature in districts_geojson.get("features", []):
            props = feature.get("properties", {})
            if props.get("state_id", "").upper() == state_id_clean:
                centroid_data = props.get("centroid", {"lat": 20.5937, "lon": 78.9629})
                results.append(
                    DistrictSummary(
                        id=props.get("id"),
                        name=props.get("name"),
                        state_id=props.get("state_id"),
                        state_name=props.get("state_name"),
                        headquarters=props.get("headquarters"),
                        area_sq_km=props.get("area_sq_km"),
                        agro_climatic_zone=props.get("agro_climatic_zone"),
                        centroid=Centroid(**centroid_data),
                    )
                )

        return results

    def get_district_by_id(self, district_id: str) -> Optional[DistrictDetail]:
        """Fetches detailed properties and geometry for a specific district."""
        districts_geojson = self._load_districts_geojson()
        district_id_clean = district_id.strip().upper()

        for feature in districts_geojson.get("features", []):
            props = feature.get("properties", {})
            if props.get("id", "").upper() == district_id_clean:
                centroid_data = props.get("centroid", {"lat": 20.5937, "lon": 78.9629})
                return DistrictDetail(
                    id=props.get("id"),
                    name=props.get("name"),
                    state_id=props.get("state_id"),
                    state_name=props.get("state_name"),
                    headquarters=props.get("headquarters"),
                    area_sq_km=props.get("area_sq_km"),
                    agro_climatic_zone=props.get("agro_climatic_zone"),
                    elevation_m=props.get("elevation_m"),
                    dominant_soil=props.get("dominant_soil"),
                    centroid=Centroid(**centroid_data),
                    geometry=feature.get("geometry"),
                    dataset_scope="Development prototype sample. Not official statutory national survey data.",
                )

        return None


class RegionService:
    """Service encapsulating regional spatial queries."""

    def __init__(self, provider: Optional[GeoJSONRegionProvider] = None):
        self.provider = provider or GeoJSONRegionProvider()

    def get_states(self) -> List[StateSummary]:
        return self.provider.list_states()

    def get_districts_by_state(self, state_id: str) -> List[DistrictSummary]:
        return self.provider.list_districts_by_state(state_id)

    def get_district_by_id(self, district_id: str) -> Optional[DistrictDetail]:
        return self.provider.get_district_by_id(district_id)

    def get_states_geojson(self) -> Dict[str, Any]:
        return self.provider.get_states_geojson()

    def get_districts_geojson(self, state_id: Optional[str] = None) -> Dict[str, Any]:
        return self.provider.get_districts_geojson(state_id)


region_service = RegionService()
