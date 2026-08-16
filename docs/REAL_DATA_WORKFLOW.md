# Real Data Phase: Geospatial Dataset Inspection & Pre-Ingestion Workflow

This document outlines the standard operational procedure for inspecting, auditing, and validating official geospatial datasets in **CarbonPositive AI** before any transformation or database ingestion.

---

## 1. Core Principles & Governance Rules

When handling official datasets (such as Survey of India, Forest Survey of India, NRSC, or IMD), strictly adhere to the following rules:

1. **Never Guess CRS**: Always read the Coordinate Reference System directly from the `.prj` file, Shapefile header, or embedded GeoTIFF/GeoPackage metadata. If missing, report as `Undefined/Missing`.
2. **Never Silently Convert CRS**: Never reproject or transform coordinates during inspection.
3. **Never Repair or Overwrite Source Files**: Source files must remain immutable. Any topology cleaning or standardizations must be staged into explicit derived files.
4. **Never Fabricate Missing Information**: If an attribute or geometry is missing/null, report it as null. Do not fill with dummy or guessed values.
5. **Never Import Directly to Production Database Without Inspection**: All files must pass geometric, topological, and schema audits before any PostgreSQL/PostGIS loading.
6. **Preserve Application Behavior**: The inspection utility operates completely offline and decoupled from runtime application services.

---

## 2. Using the Dataset Inspection Utility

The inspection utility is located at:
```bash
backend/scripts/inspect_geodata.py
```

### Basic Command
Run the inspection tool against any vector (Shapefile, GeoJSON, GeoPackage) or raster (GeoTIFF) file:
```bash
python backend/scripts/inspect_geodata.py <filepath>
```

### Options
- `--json`: Output raw structured JSON for programmatic validation pipelines.
- `--samples N`: Display the first `N` attribute records (default: 5).

---

## 3. Case Study: Survey of India Administrative Boundaries

The Survey of India administrative boundary layers located in `data/india/administrative/` have been audited using this utility.

### A. State Boundaries (`STATE_BOUNDARY.shp`)
Command:
```bash
python backend/scripts/inspect_geodata.py data/india/administrative/STATE_BOUNDARY.shp
```
Key Findings:
- **Format**: ESRI Shapefile (26.23 MB)
- **Features**: 40 states, union territories, and administrative zones
- **CRS**: `LCC_WGS84` (Lambert Conformal Conic 2SP on WGS84, units: meters)
- **Geometry Types**: 24 `MultiPolygon` (60.0%), 16 `Polygon` (40.0%)
- **Total Vertices**: 1,718,792 vertices
- **Topology**: 0 nulls, 0 empty, 0 invalid geometries
- **Attribute Columns**:
  - `OBJECTID` (int64)
  - `STATE` (str): 40 unique state/UT names
  - `Shape_Leng` (float64)
  - `Shape_Area` (float64)

### B. District Boundaries (`DISTRICT_BOUNDARY.shp`)
Command:
```bash
python backend/scripts/inspect_geodata.py data/india/administrative/DISTRICT_BOUNDARY.shp
```
Key Findings:
- **Format**: ESRI Shapefile (173.96 MB)
- **Features**: 810 administrative districts
- **CRS**: `LCC_WGS84` (Lambert Conformal Conic 2SP on WGS84, units: meters)
- **Geometry Types**: 676 `Polygon` (83.5%), 134 `MultiPolygon` (16.5%), with 3D coordinate dimension
- **Topology Audit**:
  - Null geometries: 0
  - Topological Errors Detected: 1 `Ring Self-intersection` at row index `724`
- **Attribute Columns**:
  - `OBJECTID` (int64)
  - `STATE_UT` (str): 36 unique state/UT names (28 records unassigned/special zones)
  - `STATE_LGD` (str): Local Government Directory state codes
  - `DISTRICT` (str): 780 distinct district names
  - `DIST_LGD` (str): Local Government Directory district codes
  - `REMARKS` (str)
  - `Shape_Leng`, `Shape_Area` (float64)

### C. State & District Headquarters (`STATE_HQ.shp`, `DISTRICT_HQ.shp`)
Commands:
```bash
python backend/scripts/inspect_geodata.py data/india/administrative/STATE_HQ.shp
python backend/scripts/inspect_geodata.py data/india/administrative/DISTRICT_HQ.shp
```
Key Findings:
- **Format**: ESRI Shapefile Point layers
- **Features**: 34 State HQs, 742 District HQs
- **CRS**: `LCC_WGS84`
- **Geometry Types**: 100% `Point`
- **Topology**: 0 nulls, 0 invalid points

---

## 4. Pre-Ingestion Checklist

Before moving any real dataset to the ingestion pipeline:

| Step | Inspection Check | Criteria for Approval |
| :--- | :--- | :--- |
| **1** | File Completeness | All sidecar files (`.shp`, `.dbf`, `.shx`, `.prj`, `.cpg`) are present and readable. |
| **2** | CRS Identification | Explicit CRS defined in source. For LCC_WGS84, confirm standard parallels (12.472944, 35.172806, origin 24.0, central meridian 80.0). |
| **3** | Null Geometries | 0 null or empty geometries in mandatory spatial layers. |
| **4** | Topological Validity | All invalid rings or self-intersections identified and flagged for staging pipeline correction. |
| **5** | Attribute Schema | Verified column names, LGD codes, and primary administrative identifiers. |
| **6** | Coordinate Precision | Distinguish 2D vs 3D/Z coordinates and projected (meters) vs geographic (degrees). |

---

## 5. Next Steps for PostGIS Ingestion Pipeline (Future Milestone)

Once pre-ingestion inspection reports pass review:
1. **Explicit Reprojection Staging**:
   - Transform from Survey of India `LCC_WGS84` to target web standard `EPSG:4326` (WGS 84) and target metric `EPSG:7755` (India National Grid) using explicit PyProj transformations.
2. **Topology Remediation**:
   - Apply `shapely.make_valid` on flagged rows (e.g., district index 724) into a clean staging table.
3. **MultiPolygon Promotion**:
   - Ensure single `Polygon` features are cast to `MultiPolygon` to match GeoAlchemy2 PostGIS table column definition.
4. **Relational Linking**:
   - Join `STATE_LGD` and `DIST_LGD` codes to connect `districts.state_id -> states.id`.
