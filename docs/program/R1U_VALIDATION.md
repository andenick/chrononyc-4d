# Independent check of the 1888–89 survey windows

**Keep all four at neighborhood scale.** The image transfer reproduced exactly at 317,396 sampled locations. None of the 12 cross-date comparisons yielded a dependable translation. In Queens even a north–south reflection scored higher than the original survey against the 2024 mosaic. Leave the map where the file metadata places it and keep model placement disabled.

## What was checked

The [frozen design](../../research/r1/twentyfirst/verification/design.json) predates inspection of the early sheets and their extracted windows. I had seen the later imagery and prior registration work. No control point trained a transform. This is a private source and registration diagnostic. It supplies zero independent historical acceptance points. The supplementary B test checks the larger windows and datum sensitivity after the first comparison.

* The [pinned USGS originals](../../research/r1/twentyfirst/maps/pins.json) are 1:62,500. On both lower left margins I read “Surveyed in 1888-89”. Harlem 472515 also prints “Edition of Oct. 1891” at lower right. Brooklyn 8033200 carries an 1889 catalog year. I did not use the catalog year as an observation date. The adjacent sheets credit related survey work.
* [Central Park 122894 and Brooklyn 123124](R1O_PILOTS.md) are 1947 editions at 1:24,000. Central Park uses 1941 photography and 1943 roads. Brooklyn uses 1940 photography and 1942 roads. The [NYC Office of Technology and Innovation 2024 aerials](R1B_TILES.md) are cropped and reprojected privately under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The year identifies a mosaic. Each [comparison](../../research/r1/twentyfirst/verification/comparison.json) retains reference URLs and file digests.
* Render Harlem PDF at 400 DPI using GDAL, approximately 3.97 projected metres per sample. The Brooklyn TIFF samples approximately 5.29 m. These pitches describe the digital grid. Original survey accuracy, ink width and symbol displacement remain separate uncertainties.
* I inspected all four narrow triptychs and four [wider windows](../../research/r1/twentyfirst/verification/wide.json), plus the printed margins and native Brooklyn northwest corner. For the diagnostics each comparison uses the same resampled square array for all three dates. Read angles and distances only with the original scene dimensions restored. This check covers the source windows before browser scaling or optional lossy encoding.

## Reprojection and limits

I read the source CRS and affine transform with GDAL. Python independently transformed output pixel centers back to the original grid and sampled a native window with SciPy bilinear interpolation. The test shares the metadata, underlying PROJ library and source decoder with the builder. The check avoids a second call to the warp routine. Take every fourth pixel inside a 20-pixel guard, compare rounded RGB values and check alpha over every pixel. A and B share the same central PNG hashes. The B test verifies a 2.25× span about exactly the original center, so the central 4/9 on each axis corresponds to A.

| Area | Nominal minimum clearance A / B (m) | Smallest negative RGB MAE A / B, 0–255 | Mean grid alternative east, north (m) | Largest shift (m) |
|---|---:|---:|---:|---:|
| Charlotte Street | 8,651 / 8,195 | 22.51 / 30.12 | −1.45, +11.24 | 11.34 |
| Eastern Parkway | 2,171 / 1,547 | 46.34 / 70.67 | −1.36, +11.34 | 11.43 |
| Union Square | 461 / 48 | 73.24 / 85.72 | −1.37, +11.25 | 11.34 |
| Astoria | 1,202 / 817 | 21.92 / 34.04 | −1.42, +11.26 | 11.35 |

All 4 × 33,124 A and 4 × 46,225 B sample triples matched exactly. No transparent pixels occurred. The 40 altered sample sets apply ±20 pixels along each axis separately or reverse north and south. Every alteration disagrees. The minimum column above gives the least mean absolute error among the five challenges per window.

For Harlem I used its embedded neatline. For Brooklyn I densified the printed 74°–73°45′ W and 40°30′–40°45′ N limits in NAD27 as a nominal check. The inner northwest border reads about (435,293) pixels from the TIFF origin. Union Square A spans columns 522.36–647.59, rows 522.34–655.04. B begins at column 444.09, row 439.41. The west gap shrinks to roughly nine native pixels. The native window at (410,410) with size 330 × 340 shows the west neatline and the park. **Do not widen B again without checking the paper border.**

To estimate datum sensitivity I sampled the corners, edge midpoints and center of each A window. I transformed the same projected map positions via NAD27 to WGS 84 (4) and via NAD27 to NAD83 (1) then NAD83 to WGS 84 (31), using the pinned [NOAA CONUS and New York grids](../../research/r1/fourth/mn_qn/receipts.json). Values are alternative minus default in UTM 18N. This tests digital transformation choice. It cannot establish the datum of the 1880s field work. The [1947 street checks](R1D_MN_QN.md) already measured 25.24 m and 21.97 m window RMSE relative to city crossings in Manhattan and Queens. Applying either operation automatically as a historical correction would conceal uncertainty.

## Do image features agree?

I applied the fixed gradient test to the common 320 × 320 fields. The 256 × 256 central template searches ±32 samples by mean-centered normalized correlation. The four quadrants repeat independently. Rejection occurs for a peak below 0.30, margin below 0.05 to another peak over eight samples away, boundary maximum, missing contrast or quadrant spread over eight samples. These are diagnostic thresholds. The [full records](../../research/r1/twentyfirst/verification/comparison.json) retain every peak, signed offset, quadrant, mirror and cyclic wrong area. Positive offsets point east and north in the reference. No peak was applied.

| Area | Survey vs 1947 zero / peak | Survey vs 2024 zero / peak | 1947 vs 2024 zero / peak | Survey vs 2024 mirrored / wrong-area peak |
|---|---:|---:|---:|---:|
| Charlotte Street | .021 / .099 | .054 / .096 | .130 / .181 | .083 / .141 |
| Eastern Parkway | .033 / .125 | .018 / .082 | .003 / .118 | .115 / .079 |
| Union Square | −.009 / .131 | .041 / .117 | −.025 / .085 | .082 / .038 |
| Astoria | −.041 / .135 | −.059 / .042 | .048 / .101 | .059 / .040 |

All 36 self and signed shift controls recovered exactly at (0,0), (+12,+7) and (−9,−11) samples in east, north order. Each of the 12 actual comparisons failed peak, margin and quadrant tests. The quadrant spreads ranged from 21.63 to 71.06 samples. The Bronx survey vs 2024 peak also hits the search boundary. Its wrong Brooklyn reference outscored it. The mirrors outscored the originals for Brooklyn and Queens vs 2024. These counterexamples defeat a simple peak-based transfer. They say little about whether a particular road moved. The comparison includes lettering, contours, shadows, repeated block patterns, different scales and real urban changes.

## Visual decision log

| ID | Window | Earlier observation | Later challenge | Failure | Risk | Action | Decision |
|---|---|---|---|---|---|---|---|
| BX-U | Charlotte | Large clipped letters, curving double lines, thin blue branches and sparse dark marks. The wider frame shows Central Morrisania and Morrisania. | 1947 labels the park above a block edge. The aerial shows open ground, a lake and dense roofs. | Different line roles | Name or drainage mistaken for a parcel tie | Keep wider context. Seek an independent dated street survey. | Hold Charlotte alignment |
| BK-U | Plaza | Tall oval with central blue mark, radial approaches and a separate blue feature southeast. | Grand Army Plaza text and 143 overprint the later plan. A pale horizontal band crosses near row 533. Aerial paths surround a long island. | Marks are not common survey points | False pier, water or benchmark assignment | Preserve both symbols. Require a measured plan and independent ties. | Hold monument registration |
| MN-U | Union Square | Rounded opening in a diagonal block pattern, branching approaches and other openings visible when widened. | Later lettering and 46 obscure the park. The modern plaza and canopy have different boundaries. | Repeating grid, narrow sheet margin | Wrong block or edge correction | Cap context and verify independent intersections. | Hold park and parcel geometry |
| QN-U | 33rd and 31st | Contours traverse a large pale area between oblique corridors. The wider sheet shows interrupted blocks and partial lettering. | An O-shaped mark crosses the later grid. The 2024 scene contains many similar roof rows. | No secure historical crossing at the center | Reading omission as vacant land or dating street opening | Require survey and completion records tied to stable landmarks. | Hold all four corners |

## Offline replay

The first synthetic test failed at import before the checker existed. Five tests now pass. Use the pinned R1T D compact root, original USGS inputs with A and B crop directories, and the R1D NOAA grid cache. The two Python commands run separately so the optional datum grids cannot affect default sampling. PROJ may warn that a Canadian grid is absent. Neither selected transformation uses it. GDAL 3.10.3, pyproj with PROJ 9.8.1, NumPy, SciPy, Shapely and Pillow were used. Keep private montages and native windows outside the checkout.

```sh
d=research/r1/twentyfirst/verification
p=/workspace/scratch/r1t/d/pack
s=/workspace/scratch/r1u
t=/workspace/scratch/r1u-check
mkdir -p "$t"
export GDAL_PAM_ENABLED=NO PROJ_NETWORK=OFF OPENBLAS_NUM_THREADS=1
python -B -m pytest -q -p no:cacheprovider "$d/test_topo.py"
python -B "$d/check_map.py" "$p" "$s" "$t" > "$t/replay.json"
cmp "$t/replay.json" "$d/comparison.json"
python -B "$d/wide.py" "$p" "$s" "$t" /workspace/scratch/r1d-mn > "$t/wide-replay.json"
cmp "$t/wide-replay.json" "$d/wide.json"
```

For printed survey text, extract source pixel windows (390,7310,2200,600) and (4450,7280,1550,600) at Harlem 400 DPI and (165,5400,1900,530) on the Brooklyn TIFF. The Brooklyn northwest corner window is (250,160,560,564). No maps or imagery are redistributed in this report.
