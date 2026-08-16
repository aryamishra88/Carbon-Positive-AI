# CarbonPositive AI — Spatial Data Repository

This directory contains geo-spatial and environmental datasets utilized across CarbonPositive AI. Large raster files, raw satellite caches, and proprietary datasets are excluded from version control via `.gitignore`.

---

## Directory Hierarchy

| Subdirectory | Target Data Description | Expected Formats |
| :--- | :--- | :--- |
| `india/` | Administrative boundaries (National, State, District, Sub-district), Agro-Climatic Zones, Forest Survey of India (FSI) divisions | GeoJSON, Shapefile, GeoPackage (`.gpkg`) |
| `species/` | Native Indian tree species catalogs, silvicultural requirements, native ranges, wood density, carbon sequestration coefficients | CSV, JSON, Parquet |
| `climate/` | High-resolution precipitation, temperature extremes, potential evapotranspiration (PET), aridity indices (IMD / WorldClim / ERA5) | GeoTIFF (`.tif`), NetCDF (`.nc`), CSV |
| `soil/` | Soil organic carbon (SOC), pH, depth, drainage, texture class grids (ICAR-NBSS&LUP / SoilGrids) | GeoTIFF, GeoPackage |
| `landuse/` | Land Use / Land Cover (LULC), NRSC Wasteland Atlases, degraded forest areas, canopy density classes | GeoTIFF, Shapefile |
| `satellite/` | Multispectral remote sensing composites (Sentinel-2, Landsat-8/9) and derived vegetation indices (NDVI, NDWI, EVI) | GeoTIFF, COG (Cloud Optimized GeoTIFF) |

---

## Data Management Principles

1. **Spatial Reference System (SRS)**: Standardize all vector layers on `EPSG:4326` (WGS 84) for web API transmission and `EPSG:7755` / `EPSG:32643` (UTM 43N/44N) for accurate area/biomass metric calculations.
2. **Reproducible Ingestion**: Data ingestion scripts should reside in `backend/app/services/` or `data/scripts/` to document provenance.
3. **Integrity & Validation**: No placeholder or mock scientific data is committed. All datasets must reference reputable institutional sources (e.g., FSI, NRSC, ICAR, IMD, GBIF).
