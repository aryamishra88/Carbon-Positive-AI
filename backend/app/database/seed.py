"""Database seeding script for development and testing.

=============================================================================
CRITICAL DISCLAIMER:
SAMPLE DEVELOPMENT DATA — NOT AUTHORITATIVE
This script inserts non-authoritative sample/synthetic test data to verify
SQLAlchemy ORM models, PostGIS geometry types, and foreign key relationships.
It does NOT contain official statutory Indian geographic boundaries or verified
botanical metrics.
=============================================================================
"""

import sys
import logging
from sqlalchemy import text
from geoalchemy2.elements import WKTElement
from app.core.database import SessionLocal, engine
from app.models.state import State
from app.models.district import District
from app.models.species import Species
from app.models.carbon_project import CarbonProject
from app.models.plantation_site import PlantationSite

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed")

DISCLAIMER_BANNER = """
=============================================================================
SAMPLE DEVELOPMENT DATA — NOT AUTHORITATIVE
Populating synthetic development data for database testing.
=============================================================================
"""


def seed_database(clean: bool = False) -> None:
    """Populates sample development records into PostgreSQL + PostGIS database.

    Args:
        clean: If True, cleans existing sample records before re-inserting.
    """
    print(DISCLAIMER_BANNER)
    logger.info("Initializing database session...")

    if SessionLocal is None:
        raise RuntimeError("Database engine is not initialized.")

    db = SessionLocal()
    try:
        if clean:
            logger.info("Cleaning existing development records...")
            db.query(PlantationSite).delete()
            db.query(CarbonProject).delete()
            db.query(District).delete()
            db.query(State).delete()
            db.query(Species).delete()
            db.commit()

        # 1. Seed State
        sample_state = db.query(State).filter(State.code == "SAMPLE_DEV_ST").first()
        if not sample_state:
            logger.info("Seeding sample State...")
            sample_state = State(
                name="Sample Development State (Not Authoritative)",
                code="SAMPLE_DEV_ST",
                geometry=WKTElement(
                    "MULTIPOLYGON(((77.0 12.0, 78.0 12.0, 78.0 13.0, 77.0 13.0, 77.0 12.0)))",
                    srid=4326,
                ),
            )
            db.add(sample_state)
            db.flush()
        else:
            logger.info("Sample state already present.")

        # 2. Seed District
        sample_district = db.query(District).filter(District.code == "SAMPLE_DEV_DST").first()
        if not sample_district:
            logger.info("Seeding sample District...")
            sample_district = District(
                state_id=sample_state.id,
                name="Sample Development District (Not Authoritative)",
                code="SAMPLE_DEV_DST",
                geometry=WKTElement(
                    "MULTIPOLYGON(((77.2 12.2, 77.8 12.2, 77.8 12.8, 77.2 12.8, 77.2 12.2)))",
                    srid=4326,
                ),
            )
            db.add(sample_district)
            db.flush()
        else:
            logger.info("Sample district already present.")

        # 3. Seed Species
        sample_species_1 = db.query(Species).filter(Species.scientific_name == "Sample dendroflora alpha").first()
        if not sample_species_1:
            logger.info("Seeding sample Species records...")
            sp1 = Species(
                common_name="Sample Fast-Growing Native Tree (Dev Sample)",
                scientific_name="Sample dendroflora alpha",
                native_status="Native (Sample Dev)",
                water_requirement="Moderate",
                carbon_sequestration_rate=25.0,  # 25 kg CO2/tree/year
                survival_rate=0.85,
            )
            sp2 = Species(
                common_name="Sample High-Biomass Canopy Tree (Dev Sample)",
                scientific_name="Sample silvicultura beta",
                native_status="Native (Sample Dev)",
                water_requirement="Low",
                carbon_sequestration_rate=32.0,  # 32 kg CO2/tree/year
                survival_rate=0.80,
            )
            db.add_all([sp1, sp2])
            db.flush()
        else:
            logger.info("Sample species already present.")

        # 4. Seed Carbon Project
        sample_project = db.query(CarbonProject).filter(
            CarbonProject.name == "Sample Pilot Afforestation Project (Dev Prototype)"
        ).first()
        if not sample_project:
            logger.info("Seeding sample Carbon Project...")
            sample_project = CarbonProject(
                name="Sample Pilot Afforestation Project (Dev Prototype)",
                region="Sample Development Region",
                annual_emissions=500.0,
                carbon_target=600.0,
                trees_required=28236,
            )
            db.add(sample_project)
            db.flush()
        else:
            logger.info("Sample carbon project already present.")

        # 5. Seed Plantation Site
        sample_site = db.query(PlantationSite).filter(
            PlantationSite.project_id == sample_project.id
        ).first()
        if not sample_site:
            logger.info("Seeding sample Plantation Site...")
            # Note: Point geometry format is POINT(longitude latitude)
            lon = 77.5946
            lat = 12.9716
            sample_site = PlantationSite(
                project_id=sample_project.id,
                latitude=lat,
                longitude=lon,
                area=15.5,
                suitability_score=0.88,
                geometry=WKTElement(f"POINT({lon} {lat})", srid=4326),
            )
            db.add(sample_site)
            db.flush()
        else:
            logger.info("Sample plantation site already present.")

        db.commit()
        logger.info("Development seeding completed successfully.")

    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    clean_flag = "--clean" in sys.argv
    seed_database(clean=clean_flag)
