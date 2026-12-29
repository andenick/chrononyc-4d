# Checking the six survey sheets against the reader

Run `python scripts/check_early_registration.py "$E"` with the private cache containing `sources/<USGS ID>.pdf` and `maps.json`. The checker reads the [map](../../research/citywide/early-sources.json) and [window](../../research/citywide/frame-sources.json) registers, verifies source and thumbnail digests, disables PROJ network access and prevents GDAL sidecar writes. Dependencies include the GDAL command line with a PDF driver, PyProj, NumPy, SciPy, Shapely and Pillow. Its JSON report goes to standard output.

## What is independent

The checker reads each GeoPDF through GDAL at 432 dpi. It starts with the saved geographic window corners, finds the midpoint in Web Mercator and projects directly into GDAL's reported coordinate system. The reader instead starts from tile addresses and uses PyMuPDF, a specified datum pipeline and a rendering mesh. Both depend on the same scans, embedded control and PROJ mathematics. Both used inverse NAD27 to WGS 84 (4). Keep its nominal 10 m datum uncertainty separate from the scan and survey errors.

All 270 centers were checked in each contributing sheet, including extrapolated centers for edge fragments. Across 295 coordinate pairs the RMS numerical separation was 0.754 mm and the maximum was 1.115 mm at MN1101 on 472515. This measures agreement between implementations. It cannot locate a roof to that precision.

## Seams and raster check

GDAL 3.10.3 and PROJ 9.8.1 reproduced the recorded sheet membership, overlap and pixel counts for all 33,454,080 context samples, including 8,363,520 inner samples. No cell lacked coverage. Of 23 contexts crossing sheet boundaries, nine also cross inside the matched window. These are BK0601, BK0703, MN0201, MN0401, MN0661, QN0201, QN0261, QN1101 and QN1301. MN0401 spans four sheets in context but only Harlem and Paterson in the center. Continuous pixel coverage cannot establish agreement between different survey editions.

I projected every pixel center, clipped with GDAL's neatlines and bilinearly sampled the GDAL raster. After reducing the result to 176 × 176 pixels, mean absolute RGB difference from the saved WebP averaged 8.15 on a 0–255 scale. The largest was 15.79 at MN0201, a Brooklyn–Staten Island seam. All 270 direct comparisons scored better than a 12-pixel horizontal shift and a vertical flip. Different PDF decoders, sampling and compression affect these distances. The test cannot exclude smaller local errors or identify a historical feature.

## Ink versus metadata

I picked the inner printed corners on all six sheets, using top-left PDF points. To reproduce, inspect ±12 points around each embedded neatline corner at ten pixels per point. Compare each pick with its corresponding neatline vertex and multiply the Euclidean distance by 22.048611 meters per point. The following picks preserve rendering precision. A two-pixel difference alone gives 4.4 m.

| USGS sheet | NW | NE | SW | SE | RMS gap |
|---|---|---|---|---|---:|
| [Harlem 472515](CITY_NORTH_MAP.md) | 112.75,98.35 | 1066.85,98.25 | 110.95,1357.25 | 1068.45,1357.25 | 3.7 m |
| [Brooklyn 139309](CITY_EARLY_MAP.md) | 113.65,80.25 | 1071.65,80.65 | 111.55,1339.25 | 1073.65,1339.35 | 10.1 m |
| [Staten Island 255388](CITY_1898.md) | 116.15,83.05 | 1074.15,83.45 | 114.35,1342.15 | 1075.75,1342.05 | 7.0 m |
| Paterson 255300 | 109.95,63.95 | 1064.45,63.85 | 108.55,1322.65 | 1065.85,1322.85 | 6.2 m |
| Hempstead 139676 | 104.95,94.55 | 1062.55,94.35 | 103.15,1353.55 | 1064.35,1353.25 | 4.9 m |
| Oyster Bay 148121 | 118.65,93.15 | 1073.05,92.85 | 117.05,1351.75 | 1074.55,1351.85 | 9.8 m |

Across 24 picks the RMS gap is 7.4 m. The largest is 14.5 m at the thick northwest Oyster Bay corner. The graticule itself may have supplied scan control. These are internal checks, without independent surveyed ground points. The [49–71 m park discrepancies](CITY_EARLY_MAP.md) remain open. No registration adjustment, historical approval or public export follows.
