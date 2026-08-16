# Real Survey of India State Boundary Data Ingestion Guide

This document details the architecture, safety guarantees, coordinate transformation, and execution workflow for importing the official **Survey of India State Boundary Database** into **CarbonPositive AI**'s PostgreSQL + PostGIS database.

---

## 1. Dataset Provenance & Metadata

| Attribute | Specification |
| :--- | :--- |
| **Source Authority** | Survey of India |
| **File Location** | `data/india/administrative/STATE_BOUNDARY.shp` |
| **Total Features** | 40 administrative boundary records |
| **Source Projection (CRS)** | `LCC_WGS84` (Lambert Conformal Conic 2SP on WGS84 ellipsoid) |
| **Source Coordinate Units** | Metres (false easting/northing: 4,000,000 m) |
| **Source Geometries** | 16 `Polygon`, 24 `MultiPolygon` |
| **Source Topological Integrity** | 0 nulls, 0 empty, 0 invalid geometries (100% valid) |
| **Target Projection (CRS)** | `EPSG:4326` (WGS 84, degrees longitude / latitude) |
| **Target Database Column** | `states.geometry` / `administrative_disputes.geometry` (`MULTIPOLYGON`, SRID `4326`) |

---

## 2. Ingestion Principles & Safety Invariants

1. **No Geometry Simplification or Vertex Reduction**: Source boundary vertices are retained with complete fidelity.
2. **Projected Area Calculation**: Geographic area (`area_sq_km`) is calculated directly from the source metric projection (`LCC_WGS84`) before reprojecting to `EPSG:4326`.
3. **Disputed Territory Segregation**: The 4 inter-state disputed territorial polygons are segregated into the `administrative_disputes` table and strictly excluded from the sovereign `states` table.
4. **Deterministic Application Codes**: Since the source dataset contains no state codes, initial application codes (e.g. `IN-KA`, `IN-MH`) are deterministically assigned. Any unmapped name fails the import immediately.
5. **Atomic Transaction & Rollback**: The entire ingestion runs inside a database transaction. Any schema error, constraint failure, or coordinate mismatch triggers an immediate `ROLLBACK`.
6. **Dry-Run by Default**: Unless `--import` is explicitly passed, the utility operates in simulation mode with zero database writes.

---

## 3. Administrative Code Mappings

> [!IMPORTANT]
> **Initial application administrative codes; not an authoritative LGD identifier. Source object IDs and official Survey of India names are preserved separately.**

### Sovereign States & Union Territories (36 Records)
| `STATE` Name (Survey of India) | Code | Type |
| :--- | :---: | :---: |
| `ANDAMAN & NICOBAR` | `IN-AN` | Union Territory |
| `ANDHRA PRADESH` | `IN-AP` | State |
| `ARUNACHAL PRADESH` | `IN-AR` | State |
| `ASSAM` | `IN-AS` | State |
| `BIHAR` | `IN-BR` | State |
| `CHANDIGARH` | `IN-CH` | Union Territory |
| `CHHATTISGARH` | `IN-CG` | State |
| `DADRA & NAGAR HAVELI & DAMAN & DIU` | `IN-DH` | Union Territory |
| `DELHI` | `IN-DL` | Union Territory |
| `GOA` | `IN-GA` | State |
| `GUJARAT` | `IN-GJ` | State |
| `HARYANA` | `IN-HR` | State |
| `HIMACHAL PRADESH` | `IN-HP` | State |
| `JAMMU AND KASHMIR` | `IN-JK` | Union Territory |
| `JHARKHAND` | `IN-JH` | State |
| `KARNATAKA` | `IN-KA` | State |
| `KERALA` | `IN-KL` | State |
| `LADAKH` | `IN-LA` | Union Territory |
| `LAKSHADWEEP` | `IN-LD` | Union Territory |
| `MADHYA PRADESH` | `IN-MP` | State |
| `MAHARASHTRA` | `IN-MH` | State |
| `MANIPUR` | `IN-MN` | State |
| `MEGHALAYA` | `IN-ML` | State |
| `MIZORAM` | `IN-MZ` | State |
| `NAGALAND` | `IN-NL` | State |
| `ODISHA` | `IN-OD` | State |
| `PUDUCHERRY` | `IN-PY` | Union Territory |
| `PUNJAB` | `IN-PB` | State |
| `RAJASTHAN` | `IN-RJ` | State |
| `SIKKIM` | `IN-SK` | State |
| `TAMIL NADU` | `IN-TN` | State |
| `TELANGANA` | `IN-TS` | State |
| `TRIPURA` | `IN-TR` | State |
| `UTTAR PRADESH` | `IN-UP` | State |
| `UTTARAKHAND` | `IN-UK` | State |
| `WEST BENGAL` | `IN-WB` | State |

### Disputed Territorial Polygons (4 Records ➔ `administrative_disputes`)
| Source Name (`STATE`) | Code | Target Table |
| :--- | :---: | :---: |
| `DISPUTED (MADHYA PRADESH & GUJARAT)` | `DISP_MP_GJ` | `administrative_disputes` |
| `DISPUTED (MADHYA PRADESH & RAJASTHAN)` | `DISP_MP_RJ` | `administrative_disputes` |
| `DISPUTED (RAJATHAN & GUJARAT)` | `DISP_RJ_GJ` | `administrative_disputes` |
| `DISPUTED (WEST BENGAL , BIHAR & JHARKHAND)` | `DISP_WB_BR_JH` | `administrative_disputes` |

---

## 4. Execution Commands

### Step 1: Run Dry-Run Simulation (Default, Safe)
Simulates validation, coordinate transformation, area calculation, and conflict checking without modifying the database:
```bash
python backend/scripts/import_states.py data/india/administrative/STATE_BOUNDARY.shp --dry-run
```

### Step 2: Run Production Import with Development Sample Data Replacement
When ready to import real survey data and remove the initial development test placeholder (`SAMPLE_DEV_ST`):
```bash
python backend/scripts/import_states.py data/india/administrative/STATE_BOUNDARY.shp --import --replace-sample-data
```

---

## 5. Post-Import Verification Queries

After executing `--import`, run the following SQL queries to verify database integrity:

```sql
-- 1. Verify exact counts (36 sovereign states/UTs, 4 disputes)
SELECT COUNT(*) FROM states;                     -- Expected: 36
SELECT COUNT(*) FROM administrative_disputes;    -- Expected: 4

-- 2. Verify PostGIS SRID and Geometry Types
SELECT DISTINCT ST_SRID(geometry), GeometryType(geometry) FROM states;
-- Expected: 4326 | MULTIPOLYGON

SELECT DISTINCT ST_SRID(geometry), GeometryType(geometry) FROM administrative_disputes;
-- Expected: 4326 | MULTIPOLYGON

-- 3. Verify no invalid, empty, or null geometries
SELECT COUNT(*) FROM states 
WHERE geometry IS NULL OR ST_IsEmpty(geometry) OR ST_IsValid(geometry) = false;
-- Expected: 0

-- 4. Verify Union Territories vs Sovereign States
SELECT is_union_territory, COUNT(*), SUM(area_sq_km) 
FROM states 
GROUP BY is_union_territory;

-- 5. Inspect total calculated area across India
SELECT SUM(area_sq_km) AS total_india_area_sq_km FROM states;
```
