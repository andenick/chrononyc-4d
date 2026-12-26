# WS11 — Multi-Era Underlying Map & 3D Terrain Engine Audit

## 1. Clipped 2017 NYC 1-ft Bare-Earth LiDAR DEM (`RT-03`) — Zero 180 GB Download Required
Live inspection of NOAA's public coastal LiDAR bucket (`https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/`, InPort item `64732` / `64734`, NYC Open Data `7sc8-jtbz`) confirmed a `15,136`-byte master VRT (`NYC_topobathy_BE_DEM_2017_m9307_EPSG-6539.vrt`) indexing **31 bare-earth `1.0 ftUS` (`0.3048 m`) GeoTIFF tiles** in `NAD83(2011) / New York Long Island (ftUS)` + `NAVD88 height (ftUS)` (`EPSG:6360`):
- **Pilot Zone A (Bronx `40.8357, -73.8935`)**: `be_NYC_030.tif` (`1,205.20 MB`, `25000×25000 px`, `X:[1000000, 1025000] Y:[225000, 250000]`).
- **Pilot Zone B (Brooklyn `40.6735, -73.9685`)**: `be_NYC_020.tif` (`1,049.67 MB`, `24325×25000 px`, `X:[975675, 1000000] Y:[175000, 200000]`).
- **Range-Read Proof**: Both files are **BigTIFF (`ver=43`), 32-bit float, DEFLATE-compressed, internally tiled at `512×512`**, and respond with **`HTTP 206` `Accept-Ranges: bytes`**. Executing `gdalwarp -te <xmin ymin xmax ymax> /vsicurl/https://.../be_NYC_020.tif` on the CPU Cloud VM pulls only overlapping `512×512` blocks (**`< 15 MB` total HTTP transfer per pilot**) before applying `us_noaa_g2018u0.tif` (`GEOID18`: `-31.409 m` Bronx, `-31.856 m` Brooklyn) into `EPSG:4978` local ENU quantized terrain meshes (`< 1.2 MB` per pilot). USGS 3DEP (`https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage`, `1 m`) is retained as a secondary fallback.

## 2. Adversarial Audit of Temporal Terrain Cut/Fill Deltas
| Proposed Delta | Verdict | Grounded Engineering Finding & Required Change |
| :--- | :--- | :--- |
| **Mount Prospect Reservoir (`1856–1940`)** | **AMEND DATES & DEPTH** | Built `1856` atop `~198 ft` (`60.4 m`) ridge: `~3.5`-acre water surface, `20,000,000` gal capacity, `~20 ft` (`-6.1 m`) basin depth inside `+6.4 m` trapezoidal embankment. Decommissioned/razed `1935–1938` and transferred to NYC Parks (`7.79` acres) in **`1940`** (extend transition window through `1938–1940`). |
| **IRT Eastern Pkwy Subway Cut (`1915–2026`)** | **DROP PERMANENT PORTAL** | **False premise caught**: The IRT Eastern Parkway Line (`1914–1920`, Grand Army Plaza & Brooklyn Museum stations opened **`1920-10-10`**) was built **underground on two stacked levels** specifically to protect Olmsted's median trees. There is **zero open subway portal** in Blocks `1171–1184`. Limit `td_bk_irt_cut_and_cover_temp_1915_1920` strictly to temporary `1915–1920` construction trenching. |
| **Charlotte Gardens Grading (`1975–1986`)** | **AMEND FOUNDATION SPEC** | `HUD-3954` (1984) confirms **raised-ranch homes with full brick-veneer basements and integral garages** (not slab-on-grade) built after clearing `1975–1983` rubble mounds/tenement cellars. |

## 3. NYC OTI ArcGIS Online (`yG5s3afENB5iO9fj`) Complete 15-Year Orthophoto Matrix (`RT-01`)
Live directory query (`?f=json`, 46 total services) and `HEAD` tile probes (`z=17..21`) over both pilots confirmed **15 historical/biennial orthophoto MapServers**, all serving `HTTP 200` through **`z=20`** and `HTTP 404` at **`z=21`**:

| Year(s) | Exact ArcGIS Service Slug | Native Format | Probed `z=17` -> `z=20` Tile Size | Production Pyramid Cap & Caveats |
| :--- | :--- | :--- | :--- | :--- |
| `1924` | `Ortho_1924_Mosaic` | `MIXED` | `12.5 KB -> 3.8 KB` (BX) | **Cap at `z=17..18`**; steep entropy drop past `z=18` + manual georeferencing residuals |
| `1951` | `NYC_Orthos_1951` | `PNG` | `60.6 KB -> 35.6 KB` (BX) | **Cap at `z=17..18`**; transcode lossless PNG -> `KTX2 ETC1S`; manual georef offset |
| `1996` | `Ortho_1996_Mosaic` | `MIXED` (`1-ft`) | `20.4 KB -> 10.1 KB` (BX) | **Cap at `z=17..19`**; first native color mosaic (Apr/Jun 1996) |
| `2001–02` | `NYC_Orthos_2001_2` | `PNG` (`0.5-ft`) | `135.5 KB -> 74.2 KB` | Optional intermediate (`transcode PNG -> KTX2`) |
| `2004` | `NYC_Ortho_2004` | `MIXED` | `19.8 KB -> 10.6 KB` | Note **singular** `Ortho` in slug |
| `2006–18` | `NYC_Orthos_2006` .. `2018` (biennial) | `MIXED` | `~21 KB -> ~10 KB` | `2006, 2008, 2010, 2012, 2014, 2016, 2018` all live |
| `2020` | `NYC_Orthos_-_2020` | `MIXED` | `19.1 KB -> 10.3 KB` | Note **`_-_`** slug punctuation |
| `2022` | `NYC_Orthos_2022` | `MIXED` | `17.6 KB -> 9.7 KB` | Skip deprecated `DO_NOT_USE_NYC_2022_Orthos_WMA` |
| `2024` | `NYC_Orthos_2024` | `MIXED` (`0.5-ft`) | `20.2 KB -> 11.4 KB` | **Full `z=17..20`** modern reference pyramid (`12.3–14.8 MB` KTX2) |

## 4. `MapLayerEngine.ts` 4-Class Ground Compositor & Streetscape Splatmap
To stay within `<= 45 MB` Cloudflare R2 per pilot while eliminating blurry sidewalk textures in `1856–1974`, `MapLayerEngine.ts` crossfades `z=17..18` aerials into **Class C world-space procedural PBR vector splatmaps** (`1024×1024` `KTX2` tiles driven by rasterized NYC Planimetrics + historical trolley/bridle-path masks: Belgian block granite cobble, Catskill bluestone flags, Boston Rd embedded streetcar rails, Olmsted gravel bridle paths, and `1975–1984` crushed-brick vacant-lot splats) from `z=18.5..22`, keeping ground samplers on the terrain shader so building shaders remain `<= 10` fragment texture units on iOS Safari.
