#!/usr/bin/env python3
"""CarbonPositive AI — Survey of India State Boundary Ingestion CLI Utility.

Usage:
    # 1. Dry-run simulation (Default, safe, no database changes)
    python backend/scripts/import_states.py data/india/administrative/STATE_BOUNDARY.shp --dry-run

    # 2. Production import with development sample data cleanup
    python backend/scripts/import_states.py data/india/administrative/STATE_BOUNDARY.shp --import --replace-sample-data

    # 3. Production import without replacing sample data (will fail if code conflict exists)
    python backend/scripts/import_states.py data/india/administrative/STATE_BOUNDARY.shp --import

Safety Rules:
    - Never guess source CRS.
    - Never silently convert or repair geometries.
    - Never alter source shapefiles.
    - Segregate disputed features into administrative_disputes table.
"""

import sys
import os
import argparse
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parents[1]
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.geo_data.importer import StateImportManager


def print_cli_report(report: dict) -> None:
    """Prints a formatted human-readable terminal report."""
    print("=" * 80)
    print("  CARBONPOSITIVE AI — SURVEY OF INDIA STATE INGESTION REPORT")
    print("=" * 80)
    print(f"Status                  : {report['status'].upper()}")
    print(f"Execution Mode          : {'DRY RUN (No changes made)' if report['dry_run'] else 'DATABASE IMPORT (Committed)'}")
    print(f"Source Dataset Path     : {report['source_file']}")
    print(f"Source Projection CRS   : {report['source_crs']}")
    print(f"Target Projection CRS   : {report['target_crs']}")
    print("-" * 80)
    print(f"Total Features In Source: {report['total_features']}")
    print(f"  • Sovereign States/UTs: {report['normal_features']} (including {report['ut_count']} Union Territories)")
    print(f"  • Disputed Polygons   : {report['disputed_features']} (Segregated to administrative_disputes)")
    print(f"Total Geographic Area   : {report['total_area_sq_km']:,.2f} sq km (computed from source projected CRS)")
    print("-" * 80)
    print("Topological Integrity Checks:")
    print(f"  • Null Geometries     : {report['null_geometry_count']} [OK]")
    print(f"  • Empty Geometries    : {report['empty_geometry_count']} [OK]")
    print(f"  • Invalid Geometries  : {report['invalid_geometry_count']} [OK]")
    print(f"  • Duplicate Codes     : {report['duplicate_count']} [OK]")

    if report["deleted_sample_states"] > 0:
        print(f"\nSample Data Cleanup:")
        print(f"  • Removed Development States   : {report['deleted_sample_states']}")
        print(f"  • Removed Dependent Districts  : {report['deleted_sample_districts']}")

    print("\nAdministrative Codes Mapped (36 Sovereign Units):")
    cols = 4
    codes_list = report["state_codes"]
    for i in range(0, len(codes_list), cols):
        chunk = codes_list[i : i + cols]
        print("  " + "   ".join(f"{c:<10}" for c in chunk))

    print("\nDisputed Territorial Features (Segregated):")
    for dname in report["disputed_names"]:
        print(f"  • {dname}")

    bbox = report["bounding_box_wgs84"]
    print(f"\nReprojected India Extent (EPSG:4326):")
    print(f"  Longitude : {bbox['min_lon']:.4f}°E to {bbox['max_lon']:.4f}°E")
    print(f"  Latitude  : {bbox['min_lat']:.4f}°N to {bbox['max_lat']:.4f}°N")
    print("=" * 80)


def main():
    parser = argparse.ArgumentParser(
        description="CarbonPositive AI — Survey of India State Boundary Ingestion CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "filepath",
        type=str,
        nargs="?",
        default="data/india/administrative/STATE_BOUNDARY.shp",
        help="Path to STATE_BOUNDARY.shp (default: data/india/administrative/STATE_BOUNDARY.shp)",
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--dry-run",
        action="store_true",
        dest="dry_run",
        default=True,
        help="Simulate validation and transformation without committing to DB (Default)",
    )
    mode_group.add_argument(
        "--import",
        action="store_false",
        dest="dry_run",
        help="Execute production import and commit records to PostgreSQL database",
    )

    parser.add_argument(
        "--replace-sample-data",
        action="store_true",
        dest="replace_sample_data",
        default=False,
        help="Safely remove development sample state (SAMPLE_DEV_ST) and dependent sample districts",
    )

    args = parser.parse_args()
    target_path = Path(args.filepath)

    if not target_path.exists():
        print(f"[ERROR] Target shapefile does not exist: {target_path}", file=sys.stderr)
        sys.exit(1)

    try:
        manager = StateImportManager(filepath=target_path)
        report = manager.run_import(
            dry_run=args.dry_run,
            replace_sample_data=args.replace_sample_data,
        )
        print_cli_report(report)

        if args.dry_run:
            print("\n[NOTE] Dry-run mode completed successfully. To commit records to PostgreSQL, run with --import.")

    except Exception as e:
        print(f"\n[IMPORT FAILED] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
