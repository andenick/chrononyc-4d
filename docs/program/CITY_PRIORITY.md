# Which aerial comparisons need another source first?

Start with **SI9591**. Only 18.538% of the sample intersects the modern area, the tile center falls outside the mapped units and the 1996 image is blank. A single comparison here could assign the wrong island and the wrong transition date. Keep all cases open.

The checks below use the [local manifest](../../research/citywide/local.json), [four sets of reading notes](../../research/citywide/) and original cached files. The [source register](../../research/expansion/sources.json) supplies search routes. No new archive searches or historical placements are claimed. The dates name mosaics. Confirm exposure dates separately.

## 1. Resolve six spatial attribution risks

The fraction is the area of the tile inside its named 2020 NTA, divided by the tile area. It says nothing about what fraction of the neighborhood has been surveyed. I checked the manifest’s rounded centers against the original [pinned DCP geometry](../../scripts/city_sample.py) with polygon coverage tests. All six interior anchors fall in their assigned units. The tile centers differ as follows.

| NTA and place | Tile share | Center falls in | Next test |
|---|---:|---|---|
| SI9591 Hoffman & Swinburne Islands | 18.538% | No mapped NTA | Index both islands separately. Match the 1951 T-shaped pier and pointed shore to dated harbor surveys and an independent oblique. Check tide and view direction before naming the island. |
| BX0291 North & South Brother Islands | 20.879% | No mapped NTA | Extend across both shores. Locate the bright point in successive frames relative to fixed shore features. Search dated harbor charts for a marker. Leave wake and moving objects out of the controls. |
| BK0891 Lincoln Terrace Park | 24.711% | BK1704 | Clip the diagonals and court outlines to [Parks Properties](https://data.cityofnewyork.us/d/enfh-gkve). Seek a dated [Public Design Commission](https://www.nyc.gov/site/designcommission/archive/archive.page) layout and a later installed view before matching the 1951 rectangle to the blue courts. |
| MN0661 United Nations | 35.823% | MN0661 | Trace just the projections into the river. Compare preconstruction and construction-era [National Archives](https://catalog.archives.gov/) views with bulkhead surveys. Check pile shadows and tide before interpreting fill. |
| BX0491 Yankee Stadium–Macombs Dam Park | 46.079% | BX0491 | Extend the frame to the full stadium and both field edges. Match the oval, diamonds and track to separate park plans and dated ground views. Keep each footprint distinct. |
| MN1291 Highbridge Park | 49.112% | MN1291 | Use [Functional Parkland](https://data.cityofnewyork.us/d/xhvt-s4va) to separate the bend and the field from adjoining roof rows. Check earlier street layouts in [City Map Alterations](https://data.cityofnewyork.us/d/anjb-e5db). |

Retain the whole historic view alongside the clipped modern reference. For each subject, record which side of the boundary it occupies and whether the adjacent frame changes that reading.

## 2. Recover seven missing slots and isolate three partial frames

I matched all ten original tile digests to the manifest and counted pixels with alpha zero. Coordinates below start at the upper left of each 256 × 256 source. The seven fully transparent tiles share just two file digests. Keep the NTA, year and tile coordinates together even when the hashes repeat. The [browser report](../../research/citywide/qa-full.json) counts each gap twice because it tests both sides of the slider.

| NTA | Mosaic | What to request or exclude |
|---|---|---|
| QN1402 Rockaway Beach–Arverne–Edgemere | 1951 absent | Find a dated exposure south of the corridor between the 1924 rows and 1996 open plots. Check the lots against a second survey before dating clearance. |
| QN1403 Rockaway peninsula and Broad Channel | 1951 absent | Locate the selected grid by its cross street and count gaps below it in the nearest independent flights. Do not extrapolate to other parts of this long unit. |
| QN8492 Jacob Riis Park–Fort Tilden–Breezy Point Tip | 1924 and 1951 absent | Seek separate period beach surveys and dated coastal photographs. Compare the later diagonal strip in matched seasons. No early baseline here. |
| SI0301 Oakwood–Richmondtown | 1951 absent | Cross-check the branching tracks against effective street alterations and a flight showing constructed intersections. A planned grid cannot date paving. |
| SI9591 Hoffman & Swinburne Islands | 1996 absent | Request a flight bracketing 1996 after resolving the island above. Verify the pier separately from roofs beneath the canopy. |
| SI9593 Great Kills Park | 1951 absent | Trace the channel using a tidal survey and an independent frame. The 1973 Great Kills beach and marina photos in [the modern register](../../research/citywide/modern.json) lack a common camera tie to this clearing. |
| BK1501 Gravesend (East)–Homecrest | 1951 partial | Exclude 87 pixels on rows 52–53. Screen the separate opaque white band in 1924 manually before comparing roof rows. |
| QN0302 East Elmhurst | 1951 partial | Columns 206–207 are missing for all 256 rows. Test each street grid on either side against a separate exposure before joining lines across the seam. |
| QN1491 Rockaway Community Park | 1951 partial | Only 28,509 pixels carry imagery. The lower-left quadrant is wholly missing. Seek a dated shoreline survey before extending the 1924 bend into that gap. |

For replacement flights, search [USGS EROS single frames](https://doi.org/10.5066/F7610XKM) by actual footprint and nearest available dates. Preserve film, roll, exposure and all four fiducial edges. Check whether a candidate supplied the original mosaic. A second copy of the same exposure cannot corroborate the first.

## 3. Test five visible changes with independent records

These windows have four fully opaque samples and at least 99.7% area overlap. Each has a distinct shape to test. Opaque scans may still contain seams, shadows and labels. The numbers in parentheses are zoom 16 tile X/Y.

| NTA | Visual question | Independent check and reason to defer |
|---|---|---|
| MN1203 Inwood (19311/24603) | Are the parallel lines beside the 1924 diagonal, visible by 1951, tracks? | Start with [Railroad Line](https://data.cityofnewyork.us/d/anc7-97cy) for alignment. Seek dated operator track plans and a ground view of switches. Modern alignment alone cannot date service. |
| BX0201 Hunts Point (19317/24616) | Did the small roofs south of the crossing in 1951 occupy the same lots as the large pale rectangles in 2024? | Trace splits and mergers through [MapPLUTO vintages](https://www.nyc.gov/content/planning/pages/resources/datasets/mappluto-pluto-change). Compare [retired footprints](https://data.cityofnewyork.us/d/ipkp-snf6) with dated deeds and building files. Hold any unmatched lot. |
| BK1704 East Flatbush–Remsen Village (19312/24654) | Did the transverse band through the 1951 roof rows already cross the 1924 blocks? | Match both ends to [street network changes](https://data.cityofnewyork.us/d/as9z-kwsh) and dated street-opening records. Check a separate ground view for actual paving. |
| QN8491 Jamaica Bay (East) (19328/24662) | Does the straight corridor visible by 1951 cross or replace the winding channels? | Compare dated causeway drawings to tidal charts. Use [NOAA elevation data](https://coast.noaa.gov/dataviewer/) only to locate surviving embankments. A modern ridge cannot date the channel change. |
| SI0107 Mariner’s Harbor–Arlington–Graniteville (19267/24660) | When did the large lower-left roof and parking rows appear after the pale 1996 surface? | Match [permit records](https://data.cityofnewyork.us/d/ipu4-2q9a) and [occupancy certificates](https://data.cityofnewyork.us/d/bs8b-p36w) to the same footprint. Seek an intervening flight. A permit alone cannot establish completion. |

For each test save the locator, source rights, image digest, actual or uncertain date, independent controls, excluded pixels and residuals. Compare the source against a matching built-app view with the same extent and orientation. Record disagreement and absent geometry explicitly. No change to the reconstruction, publication status or round count follows from these leads.
