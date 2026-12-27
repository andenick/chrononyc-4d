# R1U · What existed before the aerials?

**Union Square appears as an oval at a meeting of diagonals on mid-century US Coast Survey sheets. The Astoria chart stops short of the study corner.** Do not draw today's Queens street grid, a creek or either corner building into that blank area. Eight [coverage checks](../../research/r1/twentyfirst/atlas/review.csv) remain open. I froze the [tests](../../research/r1/twentyfirst/atlas/design.json) before retrieval.

## Manhattan · MN/E04/T07, T02

Image from NOAA’s Office of Coast Survey Historical Map & Chart Collection, https://historicalcharts.noaa.gov. NOAA states that the maps are public domain except for navigation. This credit applies to all three excerpts. Dates below distinguish catalog year from evidence visible on the sheet.

* [MAN · Manhattan Island, T00475A-00-1855](https://historicalcharts.noaa.gov/image.php?filename=T00475A-00-1855), 1:10,000, **1855 catalog year**. The oval centered near (540,589) in the excerpt has a diagonal entering at upper left and a bend beside its lower right margin. A longer rectangular reserve farther up at (506,374) flanks the continuation of the diagonal. Reject that rectangle as Union Square. No visible original date at the oval. Green wash does not establish a pond, a particular planting, paved widths or grade.
* [BL · Cities of New York and Brooklyn, T00608-00-1857](https://historicalcharts.noaa.gov/image.php?filename=T00608-00-1857). The title in BL-13-1_2, read after a quarter turn clockwise, says Register No. 608, 1:10,000, **1855–1857** and describes compilation from surveys and city records. This corrects the catalog's “Cites.” In the detail, counting south from handwritten 23 and back up from 10 brackets the oval at (392,808) between 14th and 17th Streets. The separate northern rectangle and smaller eastern reserve persist. Treat these as related sources. A designed park on the larger sheet may represent plans or later work. No assumed date of execution.
* On the R1U B USGS Brooklyn sheet (1889 catalog) wide and early crops the open rounded center and two oblique approaches repeat. Black block ink cannot verify a solid roof. On the R1T D 1924 aerial a bright seam crosses the northern interior. Open paths and planting occupy the center, with a round feature toward the south. The 1951 park has different internal texture and the 2024 canopy and shadows obscure much of the ground. Do not fit the 1855 edge to any one of those later paths.

## Two fountains · MN/E05/T10, T11

[James Fountain proceedings, title](https://archive.org/download/jamesfountainpro00jame/page/n10.jpg), [introduction](https://archive.org/download/jamesfountainpro00jame/page/n12.jpg), [ceremony](https://archive.org/download/jamesfountainpro00jame/page/n14.jpg) and [frontispiece](https://archive.org/download/jamesfountainpro00jame/page/n9.jpg), New York, Anson D. F. Randolph & Company, Columbia University Libraries via Internet Archive. The catalog dates the volume to 1882. The title says printed for private distribution. Treat the illustration as private historical comparison only.

The published account distinguishes the May 1877 contract from the **25 October 1881** presentation of a drinking fountain on the west side. The undated plate shows a standing sculptural group, projecting basins, a broad stepped base and trees. There is no camera bearing. The present NYC Parks point 6rrm-vxj9-797-0 lies 18.54% along a horizontal section from west to east through today's M089 main polygon at scene y=29.4252 m. That is compatible with the description but cannot locate the original installation. Reject identification by the round plan of a display basin alone. No connection to a specific water main established.

## Astoria · QN/E04/T02, T07 and QN/E05/T02, T07

[HGA · Hell Gate and its Approaches, 369_5-0-1851](https://historicalcharts.noaa.gov/image.php?filename=369_5-0-1851), 1851 catalog year, 1:5,000. The detail reads Astoria, Astoria Ferry, Hallet's Cove and Pot Cove. At left there is a small inlet near (185,362) and roads by the shore. At right the other cove faces a different direction. The sheet does not name that inlet in this excerpt. It ends inland before the requested intersection. Do not identify the inlet from nearby labels or complete the roads. The 1845 harbor map's Newtown Creek by Williamsburgh is another false match.

[History of Queens County, W. W. Munsell, 1882, printed p. 279](https://archive.org/download/historyofqueensc00unse/page/n305.jpg), Columbia University Libraries via Internet Archive, US public-domain book. The Third and Fourth Ward descriptions traverse the shared Sunswick Creek, Pearce, First and Webster boundary in reverse order. This printed quotation is a boundary lead pending the deposited instrument. The catalog's page-number index pointed to a blank leaf. I verified p. 279 visually at n305. The [Steinway account](https://archive.org/download/historyofqueensc00unse/page/n326.jpg) dates works to 1873 and describes grading still underway. Its factory plate n328 does not depict the two target frontages.

The R1U B inner Queens image from the USGS Harlem sheet (October 1891) crosses a broad contour interval with sparse linework. The wider image adds grids to either side. No verified connecting line runs from the HGA creek candidate to this window. The R1T D 1924 layer shows open ground south of the avenue alongside more fragmented development north. Long roof rows appear in the 1951 and 2024 views. The [1950 ED ring](R1T_ATLAS.md) is useful for distinguishing the later crossing. Neither road presence nor absence in 1851 follows from those roofs.

## Private image receipts and replay

| File | Preview level and half-open rectangle | Size | SHA-256 |
|---|---|---|---|
| MAN13.jpg | 13 · 1160,4930 to 2110,5680 | 950 × 750 | 6b070b7e8d8368a5e2d186ca601e46884c4ab89873b2efe3162ce8a5416855b8 |
| BL14.jpg | 14 · 1440,6400 to 2520,8000 | 1080 × 1600 | 079eab683b584f37db760b70394c78b2215d145cfa56bc129eb612a59ca72ef6 |
| HGA12.jpg | 12 · 220,1030 to 1160,1480 | 940 × 450 | 77a580caef29c9cc89588e0ed0874e24b181d0ed8f88755e08506fa193ee64aa |

NOAA DZI previews use 1280-pixel tiles with one-pixel overlap. Crop coordinates start at the upper left. I joined them without rotation or warping, then saved RGB JPEG at quality 95. Native scale factors are nominally 4, 2 and 4. Rounding, tile edges and recompression preclude survey use. The B manhattan.jpg hash matches MAN13.jpg. No original scan is included. [Source receipts](../../research/r1/twentyfirst/atlas/sources.json) include restricted Rumsey metadata only. Failed LOC access was dropped. Initial NOAA searches returned invalid scale messages. Selecting All Scales resolved those requests. [Measurements](../../research/r1/twentyfirst/atlas/results.json) reproduce with Pillow and Shapely via `python research/r1/twentyfirst/atlas/replay.py /workspace/scratch` against the private cache. Append `--stage` to check the four [USGS comparisons](../../research/r1/twentyfirst/maps/pins.json) and the Manhattan inset in B. No registration, public release or construction approval.

| Check | Source | Risk | Observation | Action | Scope | Next | Status |
|---|---|---|---|---|---|---|---|
| M1 | MAN + BL | Wrong square | Diagonal pair and street count | Retain ordinal match | Block | Survey | Open |
| M2 | FNT | Wrong fixture | West placement | Separate display basin | Side | Relocation history | Open |
| Q1 | HGA | Wrong cove | Shore only | Exclude inland extrapolation | District | Tidal sheets | Open |
| Q2 | MH | Ward vs street | Reversed shared sequence | Retain names | Area | Filed map | Open |
