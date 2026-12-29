# Queens airports · open date challenges

**Hold all three placements.** The Port Authority gives independent dates for terminal generations and tower commissioning. No source examined here ties a particular BIN to a dated as-built outline. The following comparisons challenge the use of a single registry year for the entire shape.

## LaGuardia · QN8081

* In [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer/tile/16/24625/19319), **retired row 5, DOITT 925082, BIN 4439234** (1933–2020) supplies the curved orange mass and both northward arms. The western arm overlaps an apparent aircraft near (176,68). The second lies close to other aircraft. The point (278,72) is **outside** it by 1.8 display pixels, so do not claim two confirmed collisions. Open paving extends under both arms. In 1996 narrow roofs follow the arms more closely. The [Port Authority 2023 report, PDF p. 14](https://www.panynj.gov/content/dam/airports/statistics/statistics-general-info/annual-atr/ATR_2023.pdf#page=14) distinguishes a 1939 dedication from a second Terminal B in 1964. A terminal in 1951 is plausible. Assigning that later form to 1951 remains unsupported.
* **Current row 4, DOITT 1216851, BIN 4542143** (1933, 223 ft) rises inside the southeastern road loop at (236,223) over indistinct ground in [1996](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1996_Mosaic/MapServer/tile/16/24625/19319) and mottled ground in 2008. The [2015 report, PDF p. 11](https://www.panynj.gov/content/dam/airports/statistics/statistics-general-info/annual-atr/ATR_2015.pdf#page=11) dates commissioning of a **233 ft** tower to October 2010. The height differs by 10 ft. Check FAA site plans and roof versus overall height before identifying it.

## JFK · QN8381

**Current row 1, DOITT 929257, BIN 4542276** (1994, 45 ft) spans the broad wedge and eastern arm. In [1996](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1996_Mosaic/MapServer/tile/16/24656/19337) an apparent aircraft at (127,92) lies 11.3 pixels inside the wedge. The eastern arm covers pale pavement at (240,114) in 2001–02. The central surface is broken in 2006. A curved roof and eastern extension are visible in 2008. Keep the separate faceted western roof (current row 5, **1267626**) outside this challenge.

The [2023 report, PDF p. 8](https://www.panynj.gov/content/dam/airports/statistics/statistics-general-info/annual-atr/ATR_2023.pdf#page=8) dates the JetBlue Terminal 5 opening to 2008 and the international addition to 2012–14. This supports the suspected mismatch for 1996. Opening dates cannot establish roof completion or which parts of this polygon existed in 2008. Obtain dated phase drawings and survey ties before subdividing it.

## Recheck

I compared the seven aerial, dated outline and tilted views at both sites. Open `#QN8081/1951/plan/dated` and `#QN8381/1996/plan/dated` in the private reader. Use [current](https://data.cityofnewyork.us/d/5zhs-2jue) and [retired](https://data.cityofnewyork.us/d/ipkp-snf6) source responses pinned in [frame-sources.json](../../research/citywide/frame-sources.json) by window. All four local response digests matched. Row numbers are snapshot-specific. Coordinates above use a 320 × 320 north-up panel from the left and top edges. Multiply each by 31.25 for the staged polygon units, preserving interior holes. Point containment tests the overlay only. Source registration, moving objects, shadows and scan dates remain uncertain.

Port Authority annual airport traffic reports retrieved as PDFs, SHA-256

* 2015 · `a500513ac2a23dc6b5de7373de8e44cb6f4763bfd1b8a81ce187be6bc0d2808f`
* 2023 · `b3caedbddf99313933542412ef17deb1763f5010927acf05b7dd13b7ab3b53f4`
