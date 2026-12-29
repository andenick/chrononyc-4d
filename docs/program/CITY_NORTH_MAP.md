# Harlem sheet, October 1891 · Astoria, Charlotte Street and the northern windows

**Treat this as a map of broad patterns.** I checked 102 intersections with the original printed sheet and compared each to the first panel of its 1924 reader strip. The sheet encloses two pilots, two island details and 93 complete planning-area samples. Five additional samples cross its edge. None of these checks validates a building, a road opening date or a change in occupancy.

## Provenance and dates

[U.S. Geological Survey, New Jersey–New York, Harlem sheet 472515](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_Harlem_472515_1891_62500_geo.pdf). The lower left reads “Surveyed in 1888-89.” The lower right dates this edition to October 1891. The margins credit J. W. Powell as director, Henry Gannett as chief geographer and Marcus Baker as geographer in charge. The U.S. Coast and Geodetic Survey supplied triangulation. Its topography credits include New York City government, S. H. Bodfish and Frank Sutton. Scale 1:62,500. The lower margin has a tear at the scale bars. The surviving legend indicates 20-foot intervals and mean sea level.

The published 1891 map is public domain in the US. The attached FGDC XML lists no access or use constraints and warns that conditions may have changed. Private study only. No public tile export. The NJ folder and catalog state do not restrict the sheet to New Jersey.

* Retrieved 2026-12-29 03:08 UTC, HTTP 200. The original PDF is 8,958,256 bytes, SHA-256 `971df71041801428f6e5f1630d6a54db1b0e051098b3f961c0adbcc8251d7d5d`. Its first embedded XML attachment hashes to `b2c66ea2a42376b017eccf4097a3ebc5ad9c77b3613b5192d780a789f4f70377`.
* The PDF digest matches [the earlier source receipt](../../research/r1/twentyfirst/maps/pins.json). This is a larger reading of one source. The [prior registration comparison](../../research/r1/twentyfirst/verification/comparison.json) rejected direct 1947 matching for both pilots because of low scores, repetition and inconsistent shifts across the frame.
* I also inspected the bottom-right margins of [129718](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/62500/NY_Harlem_129718_1897_62500_geo.pdf) and [129719](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/62500/NY_Harlem_129719_1897_62500_geo.pdf). Both say 1897, both explicitly report partial shoreline revision in 1924, and their printing lines end in 1967 and 1964 respectively. Neither was used in the pre-1924 comparison.

## Printed controls

The corners read 74°00′ to 73°45′ W and 40°45′ to 41°00′ N. Page 1 is 1180.11 × 1441.83 PDF points. GeoPDF `LGIDict` records `PH`, `NAS-A` and meters. For the internal check, project the printed graticule as EPSG:4267 into `+proj=poly +lat_0=40.75 +lon_0=-73.875 +datum=NAD27 +units=m`. This describes the digital registration of the scan. It does not date the original survey datum to 1927.

```
x = (E + 13004.41859258645) / 22.04861111111375
y = 1441.83 - (N + 1857.371850600557) / 22.04861111111375
```

Inspect a square extending 16 points each way from the predicted point at ten pixels per point. I picked the inner ink intersections by eye from the top left. The decimal places identify pixel centers for replay.

| Graticule intersection | Predicted point | Ink pick | Gap |
|---|---|---|---:|
| Northwest | 112.807, 98.102 | 112.75, 98.35 | 5.6 m |
| Northeast | 1066.806, 98.102 | 1066.85, 98.25 | 3.4 m |
| Southwest | 111.009, 1357.249 | 110.95, 1357.25 | 1.3 m |
| Southeast | 1068.604, 1357.249 | 1068.45, 1357.25 | 3.4 m |
| West at 40°50′ N | 111.608, 937.540 | 111.75, 937.45 | 3.7 m |
| South at 73°55′ W | 430.208, 1357.552 | 429.85, 1357.65 | 8.2 m |
| 73°55′ W, 40°50′ N | 430.407, 937.843 | 430.15, 937.85 | 5.7 m |
| 73°50′ W, 40°55′ N | 749.007, 518.127 | 749.25, 518.15 | 5.4 m |

The root mean square separation is 3.7 m at the corners and 5.0 m over all eight. Two rendering pixels amount to 4.4 m. Ink thickness and doubled border rules matter. These are internal consistency checks. The graticule may have supplied the original scan controls. There are no independently surveyed ground control points in this test.

## Two pilot and two island comparisons

* **Astoria, 33rd Street and 31st Avenue** · `astoria_33_31`, center (408.62, 1289.12). A pair of diagonal lines enters along the western edge. Two contours traverse a lightly marked central tract. The wider sheet shows dark street frontages to the northwest and southeast. In 1924 a crossing, repeated dark roofs and a pale tract with paths occupy this window. The plate does not establish which pre-renumbering intersection coincides with the modern center or whether the two disputed 1921 candidates existed.
* **Charlotte Street** · `charlotte_st`, center (517.37, 925.94). A road bends across a thin blue drainage line beneath the lettering of Morrisania. Several dark marks flank the road. In 1924 the bend lies among extensive repeated roof rows. The lettering, generalized road and drainage symbols do not support carrying the later rows back to 1888–89. Resolve the crossing and grading with dated street profiles.
* **North Brother Island** · `BX0291-1`. A line of small dark rectangles and a radial circle occupy the tapering island. The 1924 outline is broader with several large rectangles and westward projections. Keep the radial symbol unidentified pending a contemporary chart legend.
* **South Brother Island** · `BX0291-2`. A single dark mark touches the northern shore of the smaller island. A dark center and pale southern rim appear in 1924. The mark cannot identify a particular surviving structure. The separate combined sample BX0291 below also crosses these waters.

## Sampling and traceability

Use the bounds in [frame-sources.json](../../research/citywide/frame-sources.json), digest `f12a72fae6151c940352eab6f63c56260d2ea9a145c454f1a3132fc516ba56e9`. For these modern bounds start at EPSG:4326 with longitude first. Offline PROJ selected inverse NAD27 to WGS 84 (4). Project 128 equal segments per edge with the formula above. Intersect each polygon with the embedded neatline after flipping its vertical axis to the same top-left origin. Fractions below measure overlap in projected area. The smallest clearance of a complete sample is approximately 157 m at QN0161. A window represents one sample within a modern planning area.

I rendered the map at eight pixels per point, rounded each projected bounding box to the nearest raster edge and inspected 192-pixel details. I then compared 176-pixel pairs in six labeled sheets, leaving the map at its registered position. Each 960 × 320 browser strip matched its recorded SHA-256. I checked the first 320 × 320 pixels from the left for each comparison. The 98 planning samples use [scene-strips.json](../../research/citywide/scene-strips.json), reader `5a821e78b334`. The four special windows use reader `9c97b2ea37a6` and also match reader `665a4a3746ac`. These checks cover the aerial panels, without any placement approval in 3D.

The [1924 mosaic](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer) is credited to NYC Office of Technology and Innovation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Local dates remain unverified. The [service metadata caveat](CITY_GAPS.md) applies here. A printed rule, scan seam, blank margin, place-name letter or omitted mark cannot establish ground conditions.

### Five partial windows

| Code | Inside | Visible comparison and exclusion |
|---|---:|---|
| MN0401 | 21.04% | The eastern sliver shows dark block edges. The aerial rail fan extends beyond coverage. |
| MN0661 | 33.92% | Northern block ends meet blue hatching. Only the upper segment of the aerial waterfront overlaps. |
| QN0201 | 33.93% | Northern contours reach the paper rule. The aerial blocks farther south have no comparison here. |
| QN0261 | 34.03% | A double line traverses the narrow north strip. Most aerial track curves lie beyond it. |
| QN1101 | 34.09% | An angled route meets blue at the north strip's east edge. Exclude the lower field pattern. |

### Bronx · 49 complete samples

| Code | Printed sheet compared with the aerial |
|---|---|
| BX0101 | Oblique crossings recur among aerial roofs. Large letters cover the map's lower edge. |
| BX0102 | A bent road and short blocks resemble the bend beside dense aerial rows. |
| BX0201 | A diagonal passes an isolated mark. The aerial shows several subdivided blocks. |
| BX0202 | Lettering in the aerial's upper band obscures comparison with the map junction. |
| BX0291 | The island tip and blue water lines correspond broadly to the northwest land and bright wake. |
| BX0301 | Heavy rectangular frontages and long aerial blocks share a sloping cross street. |
| BX0302 | Parallel ticked lines at left occupy a corridor beside dense aerial rows. |
| BX0303 | A blue line and looping road give few ties to the packed aerial roofs. |
| BX0391 | A branch of blue crosses lettering. Aerial paths surround a dark rounded patch. |
| BX0401 | Roads join on a slope. A much broader straight corridor dominates the aerial. |
| BX0402 | Closely spaced contours and parallel strokes border the strip of aerial blocks. |
| BX0403 | A dark spot lies within contours. Aerial streets flank scattered light patches. |
| BX0491 | A ticked route crosses blue hatching. The aerial shows an oval beside a curving crossing. |
| BX0492 | A single dark mark and contours offer little control over branching park paths. |
| BX0501 | Sparse marks near blue lines contrast with opposing rows of aerial roofs. |
| BX0502 | A road fork survives comparison despite a white stripe across the southern aerial edge. |
| BX0503 | Short interrupted frontages face long, densely patterned aerial blocks. |
| BX0601 | Angled roads approach a blue bend. The aerial junction has a much wider southern approach. |
| BX0602 | Irregular quadrilaterals recur in the angled streets between roof groups. |
| BX0603 | Long parallel blocks remain recognizable despite a washed-out aerial patch. |
| BX0701 | Large lettering interrupts the diagonal road. Aerial rows extend across the frame. |
| BX0702 | Rounded contour loops lie beside a ticked line. A pale diagonal cuts dark aerial ground. |
| BX0703 | The mapped road curves around blue hatching where the aerial shows a dark curved basin. |
| BX0801 | A tight contour bundle lies between roads. A broad dark strip separates aerial blocks. |
| BX0802 | A crossing over blue lines and a curved ticked route complicate comparison to the aerial grid. |
| BX0803 | A road branches eastward. The aerial shows a pale fork amid tree cover. |
| BX0901 | A diagonal crosses striped blue ground. A wide aerial road crosses faint rectangular divisions. |
| BX0902 | Twin diagonal strokes cross contours beside the line of aerial fields and roofs. |
| BX0903 | A few outlined blocks face long pale aerial rectangles. A printed credit masks the north. |
| BX0904 | The dark triangles belong to large lettering. The aerial shows fields beside rectangular roofs. |
| BX0991 | Branching blue channels contrast with a broad dark aerial channel and a narrow crossing. |
| BX1001 | A diagonal crosses thin blue drainage. Aerial blocks cluster along a broad diagonal. |
| BX1002 | The hatched eastern edge has no clear counterpart among the dark aerial plots. |
| BX1003 | Sparse contour marks offer little control for the tree-lined road. A scan boundary crosses the west. |
| BX1004 | Dense hatching wraps a curved channel. The aerial shows many smaller pale branches. |
| BX1071 | A narrow strip with paired lines has larger angular roof groups in the aerial. |
| BX1091 | Scattered rectangles follow a curved shore road. A pale fringe follows the aerial water edge. |
| BX1101 | Blue drainage and sparse contours contrast with the continuous aerial roof rows. |
| BX1102 | A diagonal cuts lettering. Parallel aerial corridors cross a broad pale area. |
| BX1103 | The route beneath lettering bends northeast. Aerial trees border a straight pale road. |
| BX1104 | A winding contour fills the window. Aerial clearings sit near the east edge. |
| BX1161 | A blue channel winds across hatching. The aerial shows a pale rectangular clearing above dark ground. |
| BX1201 | Rectangular blocks with sparse marks correspond broadly to rows of detached roofs. |
| BX1202 | A blue diagonal crosses a large letter. A narrow pale clearing cuts the aerial trees. |
| BX1203 | An oblique road passes short side streets. Several tracks converge in the lower aerial half. |
| BX1271 | Blue branches overlay brown contours. Aerial circles and paths remain visible below the scan stripe. |
| BX2691 | A ticked line parallels steep contours. The aerial shows a long pale strip through trees. |
| BX2791 | A road crosses blue water lines behind large letters. Tree cover obscures the aerial crossing. |
| BX2891 | Ticked diagonal lines parallel a thin blue line. A long aerial clearing cuts through trees. |

### Manhattan · 23 complete samples

| Code | Printed sheet compared with the aerial |
|---|---|
| MN0402 | Heavy parallel blocks recur around the broad aerial avenue. Roof subdivisions remain unresolved. |
| MN0502 | A diagonal approaches the grid. Printed copyright text and a seam cover the northern aerial blocks. |
| MN0604 | Parallel rectangular frontages face dense aerial roofs. A white scan line interrupts the north. |
| MN0701 | Interrupted block edges lack detail for the two round features in the western aerial strip. |
| MN0702 | Thin, largely unfilled street rectangles contrast with dark aerial rows along two avenues. |
| MN0703 | Contours cross several lightly marked blocks. A dark diagonal cuts the aerial grid. |
| MN0801 | Thinner marks toward the south give few ties for the bright roof near the southwest corner. |
| MN0802 | Heavy rectangular edges recur around the diagonal avenues. The aerial resolves varied interior roof tones. |
| MN0803 | An interruption in the southeast block pattern cannot locate the central bright aerial rectangle. |
| MN0901 | A wide, sparsely marked block offers little control for the aerial diamond or round roof. |
| MN0902 | Closely spaced slope lines dominate the east. Aerial paths and trees border western blocks. |
| MN0903 | A curved contour traverses thin blocks. The aerial shows much more continuous frontages. |
| MN1001 | Triangular slivers at a diagonal junction recur beside a strong scan seam. |
| MN1002 | Partial dark frontages line long blocks. The aerial shows bright roof clusters toward the north. |
| MN1101 | Dense rectangular strokes and shaded aerial interiors share a regular street rhythm. |
| MN1102 | Repeated perimeter lines simplify the alternating light and dark aerial roof rows. |
| MN1191 | A small indentation in the blue shoreline contrasts with a straight dark aerial bank. |
| MN1201 | A narrow acute junction recurs as a diagonal through long aerial blocks. |
| MN1202 | A blue line threads tight contours. Pale cuts interrupt the aerial streets. |
| MN1203 | A solitary mark sits above rolling contours. Several streets cross the aerial window. |
| MN1291 | Tightly packed contours approach water at right. A pale rough strip borders aerial blocks. |
| MN1292 | The mapped slope curls around two marks. The aerial shows a dark wooded edge against water. |
| MN6491 | Curving roads skirt blue hatching. A printed number covers part of the aerial path network. |

### Queens · 21 complete samples

| Code | Printed sheet compared with the aerial |
|---|---|
| QN0101 | Lettering spans contour lines. A broad straight corridor cuts through dense aerial blocks. |
| QN0102 | Angular blocks meet a diagonal. Individual roofs are difficult to isolate in the dark aerial. |
| QN0103 | Heavy frontage strokes flank a diagonal. Pale paths cross the southern aerial grid. |
| QN0104 | A sloping branch meets a paired line. A bright patch obscures the eastern aerial plots. |
| QN0105 | Horizontal blue hatching spans the center where the aerial shows blocks and broken light patches. |
| QN0151 | Blue water lines occupy most of the window. The aerial has a sharp dark wedge between pale expanses. |
| QN0161 | Ticked lines run below a road. Several aerial tracks diverge toward the east. |
| QN0171 | A small dark mark borders a long road. The aerial shows rows and a fine path network. |
| QN0191 | Small projections extend into blue lines. The aerial shore borders crossed paths. |
| QN0301 | Three roads converge beside contours. An aerial road bends around rectangular fields. |
| QN0302 | A road crosses undulating contours. Aerial fields meet a patch of repeated roofs to the northeast. |
| QN0303 | Several sparsely marked blocks flank a crossing. The aerial shows tight parallel rows. |
| QN0701 | A line crosses broad hatching where a straight pale strip spans dark aerial ground. |
| QN0702 | Heavy marks trace partial block edges. Smaller aerial roofs fill most of the grid. |
| QN0703 | Two undulating contours give little control for the sharply bounded pale aerial plot. |
| QN0704 | A single dark mark borders a north-south line. The aerial shows blocks beside open fields. |
| QN0705 | A blue meander crosses a straight road. A dark strip separates groups of aerial roofs. |
| QN0707 | Closely spaced block edges converge on a diagonal also visible between the roof rows. |
| QN0761 | A road fork near hatching faces an angular aerial complex split by a white seam. |
| QN1102 | A road makes a sharp bend between contours. The aerial has pale ground beside a similar bend. |
| QN8081 | Two dark marks sit west of blue water lines. Angular projections extend into the aerial water. |
