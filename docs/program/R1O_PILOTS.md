# R1O · Reading the school and Arch without WebGL

**Keep the 1947 edition at street-pattern scale.** Two apparent Charlotte Street junctions fall 44–52 m from their mapped counterparts. I initially identified the wrong Brooklyn street in the print. Two pale lines in the Brooklyn view already exist at internal tile boundaries in the federal scan. Neither printed line is a reliable wall or street. These checks do not certify registration, dates or public release.

## Before the fallback build

I used the [reservation](../../research/r1/fifteenth/pilots/reservation.json) to test the same two subjects across all five layers. I reviewed the R1N C school, Minford, 1565 Charlotte, Arch, Library and museum crops at each date. For each object I used a point inside the polygon union, independent of any visible roof or selected pixel. The school point is (52.5276, 72.0632) in scene metres. The Arch point (−118.8121, −55.9049) tests the middle of the plan symbol, including passage space. It is **not** a surveyed pier center.

The [control file](../../research/r1/fifteenth/pilots/controls.json) lists source IDs, hashes, dimensions, positions, mask areas and affected objects. Aerial pixels for P.S. 61 are (644.98, 528.73) in 1355 × 1536. Arch pixels are (519.42, 622.63) in 1536 × 1287. On the 768 × 768 projected maps the respective coordinates are (365.57, 264.37) and (259.71, 371.55). Pixel edges start at the upper left and y increases down. These are locator expectations, not image correspondences.

| Layer | Charlotte Street · BIN 2009865 | Eastern Parkway · BIN 3347227 |
|---|---|---|
| 1924 | Rear projection against a bright yard. The stepped roof supports identification, not an opening date. | An opening cuts a dark projection. The casting point and displacement remain unresolved. |
| 1947 map | Central Park 122894 uses 1941 photography and 1943 roads. The outline lands on the pale park side of the street symbol. | Brooklyn 123124 uses 1940 photography and 1942 roads. The cross and 143 are printed marks near the Arch. Do not snap the plan to them. |
| 1951 | A broad dark strip obscures the north edge. | The dark bar is visible but the opening is hard to resolve. |
| 1996 | The rear wing meets a pale rectangle. The roof and outline are laterally offset. | The bright gap is easier to distinguish. The dark silhouette is still offset. |
| 2024 | The court markings and track differ from 1996. The paint date is unknown. | A dark perimeter obscures the center during the [2023–25 restoration period](R1G_PILOTS.md). A mosaic label cannot date a construction phase. |

The [NYC OTI imagery](R1B_TILES.md) is cropped and projected under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [USGS Central Park](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Central%20Park_122894_1947_24000_geo.tif) and [Brooklyn](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Brooklyn_123124_1947_24000_geo.tif) historical topographic sheets are federal 1:24,000 maps. Their source photography years drive the July 1 filter, rather than the edition year. The date is a convention, not the exposure day. Only facts and digests enter this record.

## Primary checks

**P.S. 61.** The [1919 plan](R1D_BX_BK.md) supports a five-story proposal. A 1921 building-layer date and 1922 inspection history [differ](R1H_PILOTS.md). New [DOB queries](../../research/r1/fifteenth/pilots/receipts.json) separate a temporary fence job 201024998, signed off January 25, 2010, from playing area work 201024097, signed off August 25, 2010. The former explicitly cites the latter. Searching for “yard” alone missed both. Another false lead is 200391147, marked withdrawn despite a signoff field. Do not use it to date visible roof work.

A2 201199782 includes a roof replacement proposal, parapet masonry, drainage and equipment, fully permitted June 17, 2020 without a returned signoff. X00679970-I1 concerns blowers, exhausters, equipment pads and a structural roof slab. The NOW first-permit date is February 21, 2024 and signoff September 29, 2026 in the retrieved record. Neither establishes which pieces are visible in 2024. Multiple filing suffixes cannot be counted as separate installations. Retain the distinction between historical school mass, later roof details and yard changes.

**Brooklyn Museum.** [Brooklyn Daily Eagle, Pictorial History of Brooklyn, October 26, 1916, printed p. 48, photograph 15](https://archive.org/download/pictorialhistory00weyr/page/n49.jpg) shows the domed center, portico and a broad staircase. The caption identifies the museum on Eastern Parkway and a water tower in the right background. This is a publication bound, without a date of exposure, scale or surveyed tower position. The [1966 designation LP-00155](https://s-media.nyc.gov/agencies/lpc/lp/0155.pdf) names block 1183, lot 26, and dates entrance step removal to 1936. It describes a six-column portico. The [NYC landmark record](https://data.cityofnewyork.us/d/gpmc-yuvp) for 3029667 gives 200 Eastern Parkway, an 1893–1915 range, and a glass entrance pavilion and plaza added in 2004. The inventory tab uses the lot label 186 Eastern Parkway. Distinguish the two labels using BBL 3011830026.

DOB 301053053 describes architectural entrance work, signed off May 10, 2004. Job 301065442 describes sprinkler modifications for the same type of upgrade and was signed off September 29. Neither dates public access, fabrication, demolition of the whole building or the exact photo. A current outline cannot convey the changes between the 1924 staircase era, the intermediate frontage and 2024. The 1916 publication is pre-1931 US material. LPC and DOB records are cited for facts only. No scan or derivative is included.

## Error and decision register

| Subject | Prior risk | Check | Observed | Alternative | Decision | Limit | Next control |
|---|---|---|---|---|---|---|---|
| School | Roof used as a curb | Charlotte crossings | Printed junctions fall south | Symbol generalization or misidentification | No shift | No historical axis survey | Dated intersection ties |
| Minford | Center test misses stripe | Full plan intersection | 5.248 m² in 1924 mask | Modern model overlays older row | Warn on intersection | No historical corner | Alternate exposure |
| 1565 | Fallback bypasses hold | Select three historic claims | All withheld | Different lot and numbering histories | Keep holds | No parcel chain | Dated lot roll |
| Arch | Map cross treated as benchmark | Inspect 143 symbol | Cross near selected bar | Distinct cartographic convention | No control | Pier locations not measured | Survey plan |
| Library | Edition dates structure | Match 1940 vs 1941 | Eligibility changes | Earlier shell may exist | Keep dates separate | No shell shape | As-built plan |
| Museum | Wall inferred from stripe | Aerial mask and map line | Both pass across current outline | Distinct raster artifacts | No wall tie | Different grids | Adjacent scan |
| Brooklyn map | Vertical line overlooked | Tile edge vs center | Strong edge pattern | Encoding or scan processing | Preserve source warning | Cause unverified | Different scan edition |
| Street ID | False crossing | DCP topology | Two absent and one remote | Underhill sequence fits better | Reject initial names | Alternatives post hoc | Contemporary named sheet |

### Damage versus displacement

The 1924 masks intersect six Bronx plans and one Brooklyn plan. The center point is clear on both challenged subjects. The masked portions are 1.14% of the modern 1554 Minford outline and 5.78% of the museum outline (448.266 m²). These hits concern image condition only. No Minford building dated to the 1924 frame follows from the test.

For a separate **1947** diagnostic I compared each grayscale value with the mean three pixels to either side, counting excess over 20 levels perpendicular to each line. The strongest Brooklyn projected row 533 scores 603 of 768 and column 446 scores 408. Row 533 crosses the museum's current outline. Neither crosses the Arch. Column 446 also intersects a withheld reservoir proxy. No mask was added.

The native Brooklyn scan carries corresponding peaks at row 4607 (418/490) and column 2047 (246/409) of the original sheet, using transects through the approximate projected window. These are final rows or columns of 512-pixel raster blocks. Across the full sheet, 11/16 tested boundary rows and 9/13 boundary columns have over 40% high-contrast samples. Shifting each transect 256 pixels back yields zero such rows or columns. The Central Park sheet has zero such extremes at boundaries and midpoints. This supports a source artifact already present before viewing. The thresholds are exploratory after seeing the lines, not a detection standard.

For a separate control I recorded [five readings](../../research/r1/fifteenth/pilots/reads.json) before comparing the symbols with [DCP mapped streets](https://data.cityofnewyork.us/d/g6zj-tzgn) in EPSG:32618. The [results](../../research/r1/fifteenth/pilots/crossings.json) retain my mistaken names. Charlotte at Crotona Park East and Boston Road gave 52.42 and 44.31 m separations. The six-pixel reading allowance spans up to 6.43 m there, excluding larger projection and identification errors. In Brooklyn, Vanderbilt has no mapped intersection in the query with Eastern Parkway or St. John's Place. Its Sterling crossing is 292.98 m away. Treat all three first guesses as failed identifications. I tested Underhill with Eastern Parkway, Lincoln Place and St. John's Place only after checking the nearest lines. Those alternatives give 23.56, 17.67 and 25.17 m respectively, versus a six-pixel allowance of up to 7.79 m. This comparison cannot validate a registration or correct the camera.

## Independent browser review

Candidate A, launcher `448fbde1adeb2309b4b22605bd7d4e33e5b8581be2c3913fdf9cdd7d214c2ae5`. I used loopback Chromium at 1366 × 900 with WebGL and GPU disabled and verified no WebGL 2 context. [Tap checks](../../research/r1/fifteenth/pilots/tap.py) compute pointer positions directly from the reserved points, canvas dimensions and source bounds. All ten taps located the intended subject. All ten source-only fit views correlated above 0.9997 with the selected layer after grayscale reduction to 80 × 80. The [browser record](../../research/r1/fifteenth/pilots/browser-a.json) shows no page or console errors. This is a display check and cannot measure historical fit.

I inspected both five-layer sets plus two damage selections and the Library challenge. The Arch bar stays below the displaced 1924 shadow, the school selection misses the printed block in 1947 and the 1996 school outline cuts across the east roof return. The default school framing clips the southern part of the 2024 running track. Pink damage markings cross the selected museum and clip the Minford corner when 2024 records are shown over 1924. The warnings clear on switching to 1951. The Library is withheld when following the 1940 source photography and eligible when manually selecting July 1941. This tests the app's February 1941 rule, not absence of earlier construction. Both Minford records stay withheld in 2003 and 2013 and appear by 2014. The three disputed Charlotte proxies stay hidden even at dates within their dossier spans.

### Candidate B

I repeated the same disabled-WebGL browser run on launcher `8c98a1b90fbfa5ce774ea890d0170777ab0b37efba64806253c4f4e4706d1f5b` and inspected 13 fresh captures. [All ten taps and image checks](../../research/r1/fifteenth/pilots/browser-b.json) matched A. Each date, eligible count and correlation remained identical. No console or page errors occurred. Both scan warnings, manual date changes and five hold challenges passed again.

The school view now shows the full oval track and Boston Road. The lower magnification reduces roof detail but also makes the 1947 park mismatch apparent in a single frame. The Brooklyn map note explicitly excludes using the printed cross to position piers. The museum warns about stairs and both source artifacts, and the Library remains withheld in the 1940 comparison despite a dark map symbol and pale line. The 1951 Arch opening remains indistinct. No new shift, inferred demolition or historical acceptance follows. Testing here covered desktop Chromium and the two pilot areas.

### Offline replay

Use project Python with NumPy, pyproj, Shapely 2, Pillow and Playwright plus system Chromium. The audit takes the private R1N C pack, R1F municipal centerlines, original USGS scans and [14 bounded records](../../research/r1/fifteenth/pilots/receipts.json). The browser replay binds to loopback only. Keep its output outside the repository.

```sh
P=research/r1/fifteenth/pilots
S=/workspace/scratch
python "$P/locate.py" "$S" | diff "$P/controls.json" -
python "$P/crossings.py" "$S" | diff "$P/crossings.json" -
python "$P/evidence.py" "$S/r1o-pilots"
python "$P/tap.py" "$S/r1o/b/pack" "$S/r1o-pilots/replay" | diff "$P/browser-b.json" -
```

The last command checks this specific local build. Document review of the 1916 print and LP-00155 still requires reading the referenced pages. File checks alone cannot verify what those pages depict.
