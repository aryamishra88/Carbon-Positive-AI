#!/usr/bin/env python3
"""Survey of India State Boundary Inventory & Administrative Values Listing Script.

Usage:
    python backend/scripts/list_admin_values.py

Description:
    Reads STATE_BOUNDARY.shp, extracts all unique state/UT/disputed records,
    detects specific administrative & dispute flags, and exports an audit CSV to
    data/india/administrative/state_boundary_inventory.csv without modifying the source shapefile.
"""

import sys
import csv
import re
from pathlib import Path
from typing import List, Dict, Any
import geopandas as gpd

# Default paths relative to project root
DEFAULT_SHP_PATH = Path("data/india/administrative/STATE_BOUNDARY.shp")
DEFAULT_CSV_PATH = Path("data/india/administrative/state_boundary_inventory.csv")

# Known Union Territory names / keywords for candidate categorization
UT_KEYWORDS = [
    "DADRA",
    "DAMAN",
    "NAGAR HAVELI",
    "DIU",
    "JAMMU AND KASHMIR",
    "LADAKH",
    "CHANDIGARH",
    "DELHI",
    "LAKSHADWEEP",
    "ANDAMAN & NICOBAR",
    "PUDUCHERRY",
]


def is_ut_candidate(state_name: str) -> bool:
    """Checks if a state/UT name is a Union Territory candidate."""
    s_upper = state_name.upper()
    if "DISPUTED" in s_upper:
        return False
    return any(ut in s_upper for ut in UT_KEYWORDS)


def inspect_and_list_admin_values(
    shp_path: Path = DEFAULT_SHP_PATH,
    csv_path: Path = DEFAULT_CSV_PATH,
) -> List[Dict[str, Any]]:
    """Reads STATE_BOUNDARY.shp and generates terminal listing and inventory CSV.

    Args:
        shp_path: Path to STATE_BOUNDARY.shp.
        csv_path: Target path for output CSV report.

    Returns:
        list of dicts containing parsed record metadata.
    """
    if not shp_path.exists():
        print(f"[ERROR] Shapefile not found at: {shp_path}", file=sys.stderr)
        sys.exit(1)

    print("=" * 105)
    print("  CARBONPOSITIVE AI — SURVEY OF INDIA STATE BOUNDARY VALUES AUDIT")
    print("=" * 105)
    print(f"Reading dataset: {shp_path.resolve()}")

    # Read shapefile in read-only mode
    gdf = gpd.read_file(shp_path)
    print(f"Total features found: {len(gdf)}")
    print(f"Source CRS: {gdf.crs.name if gdf.crs else 'Undefined'}")
    print("-" * 105)

    records: List[Dict[str, Any]] = []

    for _, row in gdf.iterrows():
        oid = int(row.get("OBJECTID", 0))
        state_name = str(row.get("STATE", "")).strip()
        geom_type = str(row.geometry.geom_type) if row.geometry is not None else "None"
        area_val = float(row.get("Shape_Area", 0.0))

        s_upper = state_name.upper()

        # Keyword checks requested (word boundary to prevent ANDAMAN matching DAMAN)
        has_disputed = bool(re.search(r"\bDISPUTED\b", s_upper))
        has_jammu = bool(re.search(r"\bJAMMU\b", s_upper))
        has_ladakh = bool(re.search(r"\bLADAKH\b", s_upper))
        has_daman = bool(re.search(r"\bDAMAN\b", s_upper))
        has_nagar_haveli = bool(re.search(r"\bNAGAR\s+HAVELI\b", s_upper))

        ut_candidate = is_ut_candidate(state_name)

        rec = {
            "objectid": oid,
            "state_name": state_name,
            "geometry_type": geom_type,
            "area_source_crs": area_val,
            "area_sq_km": round(area_val / 1_000_000.0, 2),
            "contains_disputed": has_disputed,
            "contains_jammu": has_jammu,
            "contains_ladakh": has_ladakh,
            "contains_daman": has_daman,
            "contains_nagar_haveli": has_nagar_haveli,
            "is_disputed": has_disputed,
            "is_union_territory_candidate": ut_candidate,
        }
        records.append(rec)

    # Print Table
    print(f"{'OID':<4} | {'STATE NAME':<44} | {'GEOM TYPE':<12} | {'AREA (SQ KM)':>13} | {'DISPUTED':<8} | {'UT':<5} | {'SPECIAL KEYWORDS'}")
    print("-" * 105)

    for r in records:
        special_tags = []
        if r["contains_disputed"]:
            special_tags.append("DISPUTED")
        if r["contains_jammu"]:
            special_tags.append("JAMMU")
        if r["contains_ladakh"]:
            special_tags.append("LADAKH")
        if r["contains_daman"]:
            special_tags.append("DAMAN")
        if r["contains_nagar_haveli"]:
            special_tags.append("NAGAR_HAVELI")

        tags_str = ", ".join(special_tags) if special_tags else "-"

        print(
            f"{r['objectid']:<4} | "
            f"{r['state_name']:<44} | "
            f"{r['geometry_type']:<12} | "
            f"{r['area_sq_km']:>13,.2f} | "
            f"{str(r['is_disputed']):<8} | "
            f"{str(r['is_union_territory_candidate']):<5} | "
            f"{tags_str}"
        )

    print("-" * 105)

    # Export CSV
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    csv_columns = [
        "objectid",
        "state_name",
        "geometry_type",
        "area_source_crs",
        "is_disputed",
        "is_union_territory_candidate",
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_columns)
        writer.writeheader()
        for r in records:
            writer.writerow({k: r[k] for k in csv_columns})

    print(f"\n[OK] CSV report successfully generated at: {csv_path.resolve()}")
    print("=" * 105)

    return records


if __name__ == "__main__":
    # Support custom filepath arguments if passed via CLI
    shp_input = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SHP_PATH
    csv_output = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_CSV_PATH
    inspect_and_list_admin_values(shp_path=shp_input, csv_path=csv_output)
