#!/usr/bin/env python3
"""CarbonPositive AI — Geospatial Dataset Inspection CLI Utility.

Usage:
    python backend/scripts/inspect_geodata.py <filepath>
    python backend/scripts/inspect_geodata.py <filepath> --json
    python backend/scripts/inspect_geodata.py <filepath> --samples 10

Principles:
    - Never guess CRS.
    - Never silently convert CRS.
    - Never repair or modify the source file.
    - Never fabricate missing information.
    - Never import anything into PostgreSQL.
"""

import sys
import os
import json
import argparse
from pathlib import Path
from typing import Dict, Any

# Ensure backend root is on Python module search path
backend_dir = Path(__file__).resolve().parents[1]
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from geo_data import inspect_geospatial_file


def format_vector_report(report: Dict[str, Any]) -> str:
    """Formats a human-readable CLI report for vector datasets."""
    f_meta = report["file_metadata"]
    geom_prof = report["geometry_profile"]
    crs_info = report["crs"]
    bbox = report["bounding_box"]
    admin_fields = report["administrative_fields"]

    lines = []
    lines.append("=" * 80)
    lines.append("  CARBONPOSITIVE AI — GEOSPATIAL DATASET INSPECTION REPORT")
    lines.append("=" * 80)
    lines.append("")

    # 1. File Path & Format
    lines.append("[1] FILE IDENTIFICATION")
    lines.append(f"    • File Path   : {f_meta['absolute_path']}")
    lines.append(f"    • File Name   : {f_meta['filename']}")
    lines.append(f"    • File Format : {f_meta.get('format', 'Vector')}")
    lines.append(f"    • File Size   : {f_meta['size_human']} ({f_meta['size_bytes']:,} bytes)")
    lines.append("")

    # 2. Number of Features
    lines.append("[2] FEATURE METRICS")
    lines.append(f"    • Total Features (Rows) : {report['features_count']:,}")
    lines.append(f"    • Total Columns         : {len(report['columns'])}")
    lines.append("")

    # 3. Coordinate Reference System (CRS)
    lines.append("[3] COORDINATE REFERENCE SYSTEM (CRS)")
    if crs_info["defined"]:
        epsg_display = f"EPSG:{crs_info['epsg']}" if crs_info["epsg"] else "No standard EPSG code (Custom/Local CRS)"
        lines.append(f"    • CRS Name      : {crs_info['name']}")
        lines.append(f"    • EPSG Code     : {epsg_display}")
        lines.append(f"    • Is Projected  : {crs_info.get('is_projected')}")
        lines.append(f"    • Is Geographic : {crs_info.get('is_geographic')}")
        lines.append(f"    • Axis Units    : {crs_info.get('axis_units')}")
        if crs_info.get("to_string"):
            lines.append(f"    • Proj String   : {crs_info['to_string']}")
    else:
        lines.append("    [!] WARNING: NO CRS DEFINED IN SOURCE FILE (CRS = None)")
        lines.append("    [!] Strict Policy: CRS is NOT guessed. Source projection must be verified.")
    lines.append("")

    # 4. Geometry Types & Dimensionality
    lines.append("[4] GEOMETRY PROFILING")
    if geom_prof.get("has_geometry_column"):
        lines.append(f"    • Primary Geometry Type : {geom_prof.get('primary_geometry_type')}")
        lines.append(f"    • Mixed Geometry Types  : {'YES [!]' if geom_prof.get('is_mixed_geometry_types') else 'No (Uniform)'}")
        lines.append(f"    • Has 3D/Z Dimension    : {'YES' if geom_prof.get('has_z_dimension') else 'No (2D Coordinates)'}")
        lines.append("    • Breakdown by Type     :")
        for gtype, ginfo in geom_prof.get("geometry_type_breakdown", {}).items():
            lines.append(f"        - {gtype:<20}: {ginfo['count']:>6,} features ({ginfo['percentage']:>5.1f}%)")

        vstats = geom_prof.get("vertex_statistics")
        if vstats:
            lines.append(f"    • Total Vertices        : {vstats['total_vertices']:,}")
            lines.append(f"    • Avg Vertices/Feature  : {vstats['avg_vertices_per_feature']:,} (min: {vstats['min_vertices_per_feature']}, max: {vstats['max_vertices_per_feature']})")
    else:
        lines.append("    • No geometry column detected.")
    lines.append("")

    # 5. Bounding Box
    lines.append("[5] EXTENT & BOUNDING BOX")
    if bbox:
        lines.append(f"    • Min X (West)  : {bbox['minx']:,.4f}")
        lines.append(f"    • Min Y (South) : {bbox['miny']:,.4f}")
        lines.append(f"    • Max X (East)  : {bbox['maxx']:,.4f}")
        lines.append(f"    • Max Y (North) : {bbox['maxy']:,.4f}")
        width = bbox['maxx'] - bbox['minx']
        height = bbox['maxy'] - bbox['miny']
        lines.append(f"    • Span          : Width={width:,.4f}, Height={height:,.4f}")
    else:
        lines.append("    • Bounding box is undefined (no valid geometry coordinates).")
    lines.append("")

    # 6. Topological Validity & Null Checks
    lines.append("[6] TOPOLOGY & DATA INTEGRITY")
    lines.append(f"    • Null Geometries    : {report['null_geometry_count']:,} " + ("[OK]" if report['null_geometry_count'] == 0 else "[!] NULL GEOMETRIES PRESENT"))
    lines.append(f"    • Empty Geometries   : {report['empty_geometry_count']:,} " + ("[OK]" if report['empty_geometry_count'] == 0 else "[!] EMPTY GEOMETRIES PRESENT"))
    lines.append(f"    • Invalid Geometries : {report['invalid_geometry_count']:,} " + ("[OK - All Valid]" if report['invalid_geometry_count'] == 0 else "[!] TOPOLOGICAL ERRORS DETECTED"))

    if report["invalid_geometry_count"] > 0:
        lines.append("    • Invalid Reasons Breakdown :")
        for reason, cnt in report["invalid_reasons"].items():
            lines.append(f"        - {reason}: {cnt:,} feature(s)")
        if report["sample_invalid_indices"]:
            lines.append(f"        - Sample Feature Index Rows: {report['sample_invalid_indices']}")
        lines.append("    [!] Strict Policy: Source geometries were NOT automatically repaired.")
    lines.append("")

    # 7. Column Schema Table
    lines.append("[7] ATTRIBUTE SCHEMA")
    lines.append(f"    {'Column Name':<28} {'Data Type':<16} {'Null Count':<12} {'Unique Count':<12}")
    lines.append("    " + "-" * 68)
    for col in report["columns"]:
        lines.append(f"    {col['name']:<28} {col['dtype']:<16} {col['null_count']:<12} {col['unique_count']:<12}")
    lines.append("")

    # 8. Administrative Fields Analysis
    lines.append("[8] ADMINISTRATIVE FIELDS & UNIQUE VALUES")
    if admin_fields:
        for field_name, fmeta in admin_fields.items():
            lines.append(f"    • Field: [{field_name}] ({fmeta['dtype']})")
            lines.append(f"      - Unique Count : {fmeta['unique_count']:,} distinct values (out of {fmeta['total_records']:,} rows)")
            lines.append(f"      - Null Count   : {fmeta['null_count']}")
            samples_str = ", ".join(f"'{v}'" for v in fmeta["sample_values"][:6])
            if len(fmeta["sample_values"]) > 6:
                samples_str += ", ..."
            lines.append(f"      - Sample Values: [{samples_str}]")
    else:
        lines.append("    • No recognized administrative name/code columns matched heuristic patterns.")
    lines.append("")

    # 9. Sample Records
    lines.append("[9] SAMPLE RECORDS (First Rows)")
    for i, record in enumerate(report["sample_records"], start=1):
        lines.append(f"    Row {i}:")
        for k, v in record.items():
            lines.append(f"      - {k:<20}: {v}")
    lines.append("")
    lines.append("=" * 80)

    return "\n".join(lines)


def format_raster_report(report: Dict[str, Any]) -> str:
    """Formats a human-readable CLI report for raster datasets."""
    f_meta = report["file_metadata"]
    bounds = report.get("bounds", {})
    px = report.get("pixel_size", {})

    lines = []
    lines.append("=" * 80)
    lines.append("  CARBONPOSITIVE AI — RASTER DATASET INSPECTION REPORT")
    lines.append("=" * 80)
    lines.append("")

    # 1. File Path & Format
    lines.append("[1] FILE IDENTIFICATION")
    lines.append(f"    • File Path   : {f_meta['absolute_path']}")
    lines.append(f"    • File Name   : {f_meta['filename']}")
    lines.append(f"    • File Format : {f_meta.get('format', 'Raster')}")
    lines.append(f"    • File Size   : {f_meta['size_human']} ({f_meta['size_bytes']:,} bytes)")
    lines.append("")

    # 2. Dimensions & Bands
    lines.append("[2] RASTER DIMENSIONS & BANDS")
    lines.append(f"    • Width (Columns) : {report['width']:,} pixels")
    lines.append(f"    • Height (Rows)   : {report['height']:,} pixels")
    lines.append(f"    • Total Pixels    : {report['width'] * report['height']:,} pixels")
    lines.append(f"    • Number of Bands : {report['band_count']}")
    lines.append("")

    # 3. Coordinate Reference System (CRS)
    lines.append("[3] COORDINATE REFERENCE SYSTEM (CRS)")
    if report["crs"]:
        lines.append(f"    • CRS String    : {report['crs']}")
        lines.append(f"    • Is Projected  : {report.get('is_projected')}")
        lines.append(f"    • Is Geographic : {report.get('is_geographic')}")
    else:
        lines.append("    [!] WARNING: NO CRS DEFINED IN RASTER FILE")
    lines.append("")

    # 4. Pixel Resolution & Transform
    lines.append("[4] RESOLUTION & AFFINE TRANSFORM")
    if px:
        lines.append(f"    • Pixel Width (X Res)  : {px.get('x_resolution')}")
        lines.append(f"    • Pixel Height (Y Res) : {px.get('y_resolution')}")
        lines.append(f"    • GeoTransform Matrix  : {px.get('transform')}")
    lines.append("")

    # 5. Bounds
    lines.append("[5] EXTENT & BOUNDS")
    if bounds:
        lines.append(f"    • Left (Min X)   : {bounds.get('minx'):,.4f}")
        lines.append(f"    • Bottom (Min Y) : {bounds.get('miny'):,.4f}")
        lines.append(f"    • Right (Max X)  : {bounds.get('maxx'):,.4f}")
        lines.append(f"    • Top (Max Y)    : {bounds.get('maxy'):,.4f}")
    lines.append("")

    # 6. Band Data Types & Nodata
    lines.append("[6] BAND SPECIFICATIONS")
    dtypes = report.get("data_types", [])
    nodatavals = report.get("nodata", [])
    for idx in range(report["band_count"]):
        dt = dtypes[idx] if idx < len(dtypes) else "Unknown"
        nd = nodatavals[idx] if idx < len(nodatavals) else "None"
        lines.append(f"    • Band {idx + 1:<3}: Data Type = {dt:<12} | Nodata Value = {nd}")
    lines.append("")
    lines.append("=" * 80)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="CarbonPositive AI — Geospatial Dataset Inspection CLI Utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "filepath",
        type=str,
        help="Path to the vector or raster dataset to inspect (e.g. data/india/administrative/STATE_BOUNDARY.shp)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="output_json",
        help="Output raw structured JSON report instead of formatted text",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=5,
        help="Number of sample records to display for vector datasets (default: 5)",
    )

    args = parser.parse_args()
    target_path = Path(args.filepath)

    if not target_path.exists():
        print(f"[ERROR] Specified file does not exist: {target_path}", file=sys.stderr)
        sys.exit(1)

    try:
        report = inspect_geospatial_file(target_path, sample_size=args.samples)

        if args.output_json:
            print(json.dumps(report, indent=2, default=str))
        else:
            if report.get("file_type") == "vector":
                print(format_vector_report(report))
            elif report.get("file_type") == "raster":
                print(format_raster_report(report))
            else:
                print(f"[!] Unknown file format: {report}")

    except Exception as e:
        print(f"[ERROR] Failed to inspect dataset: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
