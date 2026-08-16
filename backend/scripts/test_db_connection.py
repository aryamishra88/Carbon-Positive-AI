"""Standalone database and PostGIS connection validation script."""

import sys
from sqlalchemy import text, inspect
from app.core.database import engine, SessionLocal
from app.models.state import State
from app.models.district import District
from app.models.species import Species
from app.models.carbon_project import CarbonProject
from app.models.plantation_site import PlantationSite


def main():
    print("=" * 70)
    print("CarbonPositive AI — PostgreSQL + PostGIS Connection Test")
    print("=" * 70)

    if engine is None:
        print("[FAIL] Database engine is not initialized.")
        sys.exit(1)

    try:
        with engine.connect() as conn:
            # 1. PostgreSQL Version
            pg_ver = conn.execute(text("SELECT version();")).scalar()
            print(f"[OK] PostgreSQL Connection: Successful")
            print(f"     Version: {pg_ver}")

            # 2. PostGIS Version
            postgis_ver = conn.execute(text("SELECT PostGIS_Version();")).scalar()
            print(f"[OK] PostGIS Extension: Available")
            print(f"     PostGIS Version: {postgis_ver}")

            # 3. Geometry Columns and SRIDs
            geom_rows = conn.execute(
                text(
                    "SELECT f_table_name, f_geometry_column, srid, type "
                    "FROM geometry_columns WHERE f_table_schema = 'public' "
                    "ORDER BY f_table_name;"
                )
            ).fetchall()
            print("\n[OK] PostGIS Registered Geometry Columns:")
            for row in geom_rows:
                print(f"     - Table: {row[0]}, Column: {row[1]}, SRID: {row[2]}, Type: {row[3]}")

            # 4. Tables check
            inspector = inspect(conn)
            tables = inspector.get_table_names(schema="public")
            print(f"\n[OK] Public Tables Found: {tables}")

        # 5. ORM Models and Session Test
        session = SessionLocal()
        try:
            state_count = session.query(State).count()
            district_count = session.query(District).count()
            species_count = session.query(Species).count()
            project_count = session.query(CarbonProject).count()
            site_count = session.query(PlantationSite).count()

            print("\n[OK] ORM Record Counts:")
            print(f"     - States: {state_count}")
            print(f"     - Districts: {district_count}")
            print(f"     - Species: {species_count}")
            print(f"     - Carbon Projects: {project_count}")
            print(f"     - Plantation Sites: {site_count}")
        finally:
            session.close()

        print("\n" + "=" * 70)
        print("[SUCCESS] All PostgreSQL and PostGIS connectivity checks passed.")
        print("=" * 70)

    except Exception as e:
        print(f"\n[FAIL] Connection or verification error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
