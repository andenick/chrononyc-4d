# WS04 — NYC Multi-Era Geospatial Spine (1924–2026)
## 1. Authoritative Spatial Layers & Endpoints
- **Modern 3D & Footprints**: `DA_WISE_GML.zip` (`~916 MB` 2014 CityGML LoD2; PLUTO-enhanced `georocket` build `21.93 GB` extracted across `DA1`–`DA20`), weekly NYC Open Data **`BUILDING` (`5zhs-2jue`)** (`1.08M` rows updated `2026-12-20` with `BIN`, `BBL`, `ground_elev`, `height_roof`, `cnstrct_yr`), **`MapPLUTO 26v3`** (Oct 2026), and **2017 NYC Topobathymetric LiDAR (`7sc8-jtbz`, `180 GB`)** + NOAA 1-ft Bare-Earth DEM.
- **Historical Orthophotos & Unwatermarked Stereo Aerials**:
  - **CC BY 4.0 NYC Orthophotos**: `https://maps.nyc.gov/xyz/1.0.0/photo/{year}/{z}/{x}/{y}.png8` (`1924`, `1951`, `1996`, `2001-2`, `2004`–`2018`) and `api.nyc.gov` GeoServer TMS/WMTS (`2004`–`2024`, free API key).
  - **1954–1980 Fire-Era Gap Filler**: **USGS EROS Single Frames** (`10.5066/F7610XKM`) via M2M API—unwatermarked federal PD scans (free 400/1,000-dpi; `$30/frame + $5` on-demand 3,600-dpi `7 µm` film scans). **Never scrape watermarked `HistoricAerials.com` or Google Earth.**
- **Bronx Fire Insurance Atlases & Transit Anchors**:
  - **LOC Public-Domain Bronx Sanborns**: `1891 Vol. 10`, `1895 Vol. 3`, `1908 Vol. B`, `1910 Vol. 4`, `1918 Vol. 18` (**`1931` editions enter US public domain on January 1, 2027**); **NYPL Digital Collections** indexes **794 Bronx atlas sheets** (`1904`–`1957`).
  - **IRT Third Avenue Elevated (Bronx)**: Closed **April 29, 1973**, demolished **1974** per **LOC HAER `NY-68` (`ny1239`)**.

## 2. Precision 3D Datum Transformation (`EPSG:2263+6360` → `EPSG:4978`)
NYC CityGML (`EPSG:2263` NAD83 NYLI ftUS) and NOAA/NYC LiDAR DEMs (`EPSG:6539` horiz + `EPSG:6360` NAVD88 ftUS vert) require **NOAA GEOID18 (`us_noaa_g2018u0.tif`, 16 MB)** in PROJ `>= 9.1` with explicit 3D compound CRSes (`cs2cs EPSG:2263+6360 EPSG:4978`) so 3D Tiles align vertically to WGS84 ECEF without a ~30 m geoid-ellipsoid offset.
