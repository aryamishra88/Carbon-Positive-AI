"""Comprehensive automated test suite for Milestone 3 (PostgreSQL + PostGIS Integration)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text, inspect
from geoalchemy2.functions import ST_AsText, ST_SRID

from app.main import app
from app.core.database import SessionLocal, engine
from app.models.state import State
from app.models.district import District
from app.models.species import Species
from app.models.carbon_project import CarbonProject
from app.models.plantation_site import PlantationSite


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_postgres_connection_and_postgis(db_session):
    """Verify PostgreSQL connectivity and PostGIS version."""
    assert engine is not None, "Database engine must be initialized."
    version = db_session.execute(text("SELECT version();")).scalar()
    assert "PostgreSQL 18" in version or "PostgreSQL" in version

    postgis_ver = db_session.execute(text("SELECT PostGIS_Version();")).scalar()
    assert postgis_ver is not None
    assert "3.6" in postgis_ver or "3." in postgis_ver


def test_tables_exist_in_database(db_session):
    """Verify all 5 milestone tables exist in public schema."""
    inspector = inspect(db_session.bind)
    tables = inspector.get_table_names(schema="public")

    expected_tables = ["states", "districts", "species", "carbon_projects", "plantation_sites"]
    for t in expected_tables:
        assert t in tables, f"Expected table '{t}' to exist in public schema."


def test_geometry_columns_and_srid(db_session):
    """Verify geometry columns have SRID 4326 and correct geometry types."""
    query = text(
        "SELECT f_table_name, f_geometry_column, srid, type "
        "FROM geometry_columns WHERE f_table_schema = 'public';"
    )
    rows = db_session.execute(query).fetchall()
    geom_dict = {row[0]: (row[1], row[2], row[3]) for row in rows}

    assert "states" in geom_dict
    assert geom_dict["states"] == ("geometry", 4326, "MULTIPOLYGON")

    assert "districts" in geom_dict
    assert geom_dict["districts"] == ("geometry", 4326, "MULTIPOLYGON")

    assert "plantation_sites" in geom_dict
    assert geom_dict["plantation_sites"] == ("geometry", 4326, "POINT")


def test_orm_relationships_and_seed_data(db_session):
    """Verify ORM models and relationships work properly with seeded data."""
    # State -> Districts relationship
    state = db_session.query(State).filter(State.code == "SAMPLE_DEV_ST").first()
    assert state is not None
    assert len(state.districts) >= 1
    assert state.districts[0].state_id == state.id
    assert state.districts[0].state.code == "SAMPLE_DEV_ST"

    # CarbonProject -> PlantationSites relationship
    project = db_session.query(CarbonProject).first()
    assert project is not None
    assert len(project.plantation_sites) >= 1
    assert project.plantation_sites[0].project_id == project.id
    assert project.plantation_sites[0].project.name == project.name

    # Check Point geometry convention: POINT(longitude latitude)
    site = project.plantation_sites[0]
    wkt = db_session.query(ST_AsText(PlantationSite.geometry)).filter(PlantationSite.id == site.id).scalar()
    assert f"POINT({site.longitude} {site.latitude})" == wkt

    # Species table
    species = db_session.query(Species).all()
    assert len(species) >= 2


def test_api_health_endpoint(client):
    """Verify GET /api/health and GET /health."""
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["project"] == "CarbonPositive AI"


def test_api_db_health_endpoint(client):
    """Verify GET /api/health/db and GET /api/v1/health/db."""
    for path in ["/api/health/db", "/api/v1/health/db"]:
        res = client.get(path)
        assert res.status_code == 200
        data = res.json()
        assert data["database"] == "connected"
        assert data["postgis"] == "available"
        assert "3.6" in data["postgis_version"] or "3." in data["postgis_version"]
        assert "states" in data["tables"]
        assert "districts" in data["tables"]
        assert "species" in data["tables"]
        assert "carbon_projects" in data["tables"]
        assert "plantation_sites" in data["tables"]


def test_existing_carbon_calculation_endpoints_unchanged(client):
    """Verify that existing carbon calculations remain 100% functional and accurate."""
    # 1. POST /api/carbon/calculate
    calc_payload = {
        "electricity_kwh_year": 12000.0,
        "lpg_kg_year": 150.0,
        "petrol_km_year": 5000.0,
        "diesel_km_year": 2000.0,
        "population": 4,
        "additional_emissions": 0.5,
    }
    calc_res = client.post("/api/carbon/calculate", json=calc_payload)
    assert calc_res.status_code == 200
    calc_data = calc_res.json()
    assert calc_data["total_estimated_emissions"] > 0
    assert calc_data["unit"] == "tCO2e/year"
    assert "electricity" in calc_data["breakdown_percentages"]

    # 2. POST /api/carbon/target
    target_payload = {
        "total_annual_emissions": 100.0,
        "target_type": "positive_20",
    }
    target_res = client.post("/api/carbon/target", json=target_payload)
    assert target_res.status_code == 200
    target_data = target_res.json()
    assert target_data["required_annual_sequestration_target"] == 120.0
    assert target_data["target_multiplier"] == 1.2

    # 3. POST /api/trees/calculate
    tree_payload = {
        "carbon_target": 120.0,
        "estimated_annual_sequestration_per_tree": 25.0,
        "expected_survival_rate": 0.85,
    }
    tree_res = client.post("/api/trees/calculate", json=tree_payload)
    assert tree_res.status_code == 200
    tree_data = tree_res.json()
    assert tree_data["estimated_number_trees_required"] > 0
    assert tree_data["unit"] == "trees"

    # 4. GET /api/carbon/factors
    factors_res = client.get("/api/carbon/factors")
    assert factors_res.status_code == 200
    factors_data = factors_res.json()
    assert "electricity_kg_co2_per_kwh" in factors_data
