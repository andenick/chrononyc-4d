# R1I · Roof evidence for P.S. 61 and Brooklyn Central Library

**Use the stepped roofs as an optional study of the 2013–17 surveys.** At P.S. 61, the projection toward the schoolyard drops about 13 m below the main roof. At Central Library, the model’s circular drum stands about 13.6 m above the observed roof. Two smaller high surfaces appear elsewhere. Neither survey dates an alteration or verifies the 1941 roof.

## What changes in the study

At [P.S. 61, BIN 2009865](../../research/r1/ninth/height/zones.csv), the main roof is 23.2 m above the local ground reference. The southern projection is 10.1 m with a 14.4 m terminal strip. Two side rises reach 25.6 m and a central strip reaches 27.1 m. All six zones partition the existing 1,523.97 m² footprint. The 2013–14 medians in the two low zones are 10.14 m and 14.44 m. These findings do not identify room uses or grade levels.

At **Central Library, BIN 3029665**, eleven zones partition the 5,821.66 m² footprint. The long wings are 17.5 m above the ground reference, the middle 15.7 m, the rear crescent 9.9 m and the southern end 14.1 m. The wing zone has two components. Two roughly rectangular high surfaces reach 29.1 m near local east,north (46,−110) and (21,−150). In the earlier survey their median heights are 29.16 m and 29.12 m. Their edges remain uncertain. Avoid inferring towers, ventilation functions, portal proportions or wall thickness from those labels.

The [existing GLB generator](../../src/chrononyc/hero_landmarks_lod3.py) puts a cylinder above the 20.5 m plate. I derived its center from the extrema of the current GLB’s highest vertices. The [drum check](../../research/r1/ninth/height/drum.csv) fixes center (28.57002, −128.36805), radius 8 m and top height 29.3 m before opening the second survey.

| Surface checked | 2017 n | 2013–14 n | Earlier median / max m | Earlier mean overprediction m |
|---|---:|---:|---:|---:|
| Full nominal disk | 1,679 | 452 | 15.735 / 15.825 | 13.558 |
| Actual polygonal top | 1,665 | 449 | 15.735 / 15.825 | 13.565 |

The first mesh check failed because the cylinder has 24 sides. Fourteen 2017 points and three earlier points in the disk hit the sloped side instead of the cap. Both results are retained. No measured first return reached 16 m over the disk in either survey. This is strong evidence against the raised drum **during those observations**. It provides no basis for deleting earlier historical hypotheses.

## Independent test

I recorded the [design](../../research/r1/ninth/height/design.json) before reading site returns. Only NYC Topobathy 2017, layer 9306, informed the shapes. I inspected plan plots and binned heights, traced broad breaks, rounded study heights to decimetres and clipped the pieces to existing outlines. [zones.py](../../research/r1/ninth/height/zones.py) contains every cut and rejects invalid parts, gaps or overlaps above the area tolerance. Training included the decision about how finely to divide the entry. The actual dimensions and footprint were [frozen](../../research/r1/ninth/height/freeze.json) before using USGS Post Sandy, layer 4920. No dimensions changed following the test. Each survey has its own local ground reference. The test assesses roof height relative to local terrain. It cannot independently validate the shared footprint or establish absolute registration.

| Earlier survey, 1.5 m inset | Sample n | Original MAE / p90 abs m | Study MAE / p90 abs m |
|---|---:|---:|---:|
| School · 26.31 m flat | 2,488 | 5.104 / 16.150 | 0.308 / 0.650 |
| School · original GLB on covered rays | 1,360 | 3.575 / 10.970 | 0.310 / 0.971 |
| Library · 29.3 m upper reference | 11,420 | 13.006 / 19.275 | 0.542 / 1.146 |
| Library · 20.5 m plate | 11,420 | 4.981 / 10.485 | 0.542 / 1.146 |
| Library · current GLB | 11,420 | 5.332 / 10.535 | 0.542 / 1.146 |

[Full results](../../research/r1/ninth/height/metrics.csv) include the predeclared flat references and a separate comparison to actual current meshes. The 29.3 m flat reference represents the recorded maximum. It exaggerates the error of the actual library mesh. For each ray I rotated vertices to scene axes and interpolated the highest horizontally overlapping triangle using barycentric coordinates. The school GLB misses 1,128 of the 2,488 interior rays. Both sides of its comparison omit those misses. The study covers all interior points. No shortfall was filled with an invented zero.

On the earlier survey’s 1.5 m boundary strips, study mean absolute error rises to **2.589 m for the school and 3.343 m for the library**, with 90th percentiles of 11.188 m and 16.275 m. Roof edges mix displaced returns, setbacks, ground, wall or parapet samples. Whole-footprint study MAE is 0.848 m and 0.921 m. Within the library the entry and inner rise alone have 3.09 m and 2.50 m MAE across their full zones. Retain explicit edge warnings in any comparison. Roof pixels or measurements above those zones cannot establish a usable doorway.

### Sensitivity and spatial support

The [additional stress test](../../research/r1/ninth/height/stress.csv) takes the earlier inset observations and moves only their lookup positions by 0.5 m in each cardinal direction. The original point set and fitted geometry stay fixed. School MAE ranges from 0.312 to 0.474 m over the four perturbations and library MAE from 0.494 to 0.635 m. Westward lookup lowers library error. No shift was applied. Averaging MAE equally across occupied 4 m cells gives 0.303 m over 96 school cells and 0.513 m over 381 library cells at the original locations. Twenty-five library cells exceed 2 m MAE. Thousands of returns are spatially correlated. They do not constitute thousands of independent ground controls.

### Visual and documentary counterchecks

I compared private 1996 and 2024 OTI crops with the unchanged zones overlaid, using the corresponding scene box and WebP dimensions. At P.S. 61 the lighter 2024 central projection and the dark cross-band near its tip correspond broadly to the two lower zones. The 1996 rectangular pattern appears offset from the same cuts. The pale 2024 roof differs from 1996. The [R1H inspection record A2](../../research/r1/eighth/pilots/receipts.json), pp. 1–2 and 9, distinguishes reroofing from plaza deck work and pavers from inaccessible roofing. Do not transfer material appearance across those periods or assign the inspection’s roof numbers from LiDAR alone.

Both library photographs show long wings around a curved inner mass. In the projected disk the dominant feature is a pale roof with a neighboring shadow reaching the lower part. I see no clear circular raised outline there. Offset edges in 1996, shadows, relief displacements and the absence of a dated survey tie rule out precise optical validation. These observations likewise cannot resolve [the disputed portal and camera geometry](R1H_PILOTS.md).

## Error and decision register

| ID | Target | Error | Independent evidence | Treatment | Remaining risk | Next control | Status |
|---|---|---|---|---|---|---|---|
| I-H1 | School | Original GLB misses the extension | 1,128 inset misses | Report coverage separately | Blind rays | Exterior survey | Open |
| I-H2 | School | One height for all segments | 471 earlier southern roof returns | Show the lower projection | Reroofing since 2017 | Dated roof sections | Study |
| I-H3 | Library | Unsupported drum position | 449 earlier cap returns | Compare both geometries | Installation date unknown | Elevations by date | Study |
| I-H4 | Library | False façade precision | Entry MAE 3.09 m | Mark entry uncertain | Roof and wall offset | Surveyed threshold | Open |
| I-H5 | Both | Weak edges | Border p90 over 11 m | Keep edge errors visible | Mixed returns | Eave and wall trace | Open |
| I-H6 | Both | Level ground assumption | Ground quantiles vary by 2–3 m | Separate local datum | Horizontal tie, grade | Benchmarks and profiles | Open |

## Sources and replay

The [104 public packet receipts](../../research/r1/ninth/height/receipts.json) cover 95 LAZ data nodes, seven hierarchy responses and two EPT descriptions. Eight responses reused R1H bytes, including four low-resolution point nodes with zero eligible points in these windows. The other 96 came from NOAA’s public Entwine distribution. Packet total is 25,812,469 bytes. [OCM Partners, USGS CMGP Post Sandy NYC](https://www.fisheries.noaa.gov/inport/item/49891) and [NYC Topobathy](https://www.fisheries.noaa.gov/inport/item/64728), distributed through NOAA Office for Coastal Management, accessed December 27, 2026 UTC. The [R1H source audit](R1H_ATLAS.md) records access and timing limits. Do not assign flight days from the point times. OTI images are credited to NYC OTI under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), cropped for private comparison. SCA material remains private. No imagery, raw points or survey documents are included here.

[Coverage](../../research/r1/ninth/height/coverage.csv) reports class 2 ground medians in the first six metres outside each existing footprint. For 2017 they are 29.05 m and 46.19 m NAVD88. For 2013–14 they are 28.99 m and 46.085 m. The [reader](../../research/r1/ninth/height/returns.py) keeps non-withheld returns in the declared windows. Each private NumPy array has columns UTM easting, northing, NAVD88 metres, GPS time, classification, return number, return count, withheld flag and point source ID. Horizontal coordinates use NAD83(2011) UTM 18N EPSG 6347, elevations use EPSG 5703. Reproject through 4326 to scene EPSG 3857, then linearly map scene extent to the local box. The design uses class 1 first returns only for roof tests, excluding class 17 overlaps. Class 1 is unclassified and may include equipment or vegetation.

Run from [the audit directory](../../research/r1/ninth/height/) without Python optimization. The offline check needs only standard Python. For the complete replay use Python 3.12, NumPy 2.3.5, pyproj 3.8.0, Shapely 2.2.0 with GEOS 3.14.1, laspy 2.7.0 and lazrs. Geometry serialization and packet hashes are pinned. Use a private cache and a separate output directory outside the checkout. FULL is the R1H private build containing the two unchanged scene files and GLBs. The optional `--fetch` on packets.py retrieves only missing public packets from the recorded NOAA URLs.

```sh
python -B check.py
python -B packets.py "$CACHE"
python -B measure.py "$CACHE" "$FULL" "$OUT"
python -B stress.py "$FULL" "$OUT"
for f in *.csv
do
  cmp "$f" "$OUT/$f" || exit 1
done
```

The initial table check failed on the missing metrics file. Following the cap correction the replay verified all 104 source hashes, the fixed study payload and five CSVs byte for byte. The study remains private and unapproved.

## Independent review of the built comparison

The new [screen check](../../research/r1/ninth/height/screen.py) reads the two actual WebGL upper-surface exports at each site. It checks the frozen solids digest and all browser receipt hashes. Run `python -B screen.py "$OUT/solids.json" "$CAPTURES"` with Pillow installed. CAPTURES holds the two per-site folders produced by [the private camera replay](../../scripts/qa_r1i_sightlines.py). Each 1,536² grid starts at the southwest. East advances by column, north by row. The span is 110 m at the school and 184 m at the library.

| Site | Analytic centers | Omitted | Extra | Common centers off by >1 cm | Farthest discrepancy from a zone boundary | Study / original projected m² | Common m² |
|---|---:|---:|---:|---:|---:|---:|---:|
| School | 297,151 | 16 | 26 | 17 | 1.47 mm | 1,524.03 / 1,100.61 | 771.62 |
| Library | 405,693 | 19 | 29 | 34 | 4.47 mm | 5,821.86 / 6,031.22 | 5,819.96 |

These distances measure rasterization near cuts in local coordinates. Real-world registration remains much less certain. At the library all 14,020 pixel centers inside the nominal drum disk are 15.7 m in the study. The original cap occupies 13,852 of them. Original-only area elsewhere includes the schematic front steps. The school original covers just over half the study plan and projects an additional 328.99 m² outside it. Overlaying the two masks separately on the private 2024 image exposes large gaps over the middle projection and both sides of the main roof in the original.

I also replayed the 900 nearest-cell lookups in [each section](../../viewer/src/scene/HeightSection.ts) at every whole degree, checking elevations against the continuous study polygons. Differences above 1 cm or changes of occupancy affect 374 of 324,000 school samples and 510 of 324,000 library samples. At most six samples differ on any one cut. All lie within 32 mm and 71 mm respectively of exterior or internal edges. A single crossing can jump a full storey. Widths below refer to the displayed sampled profiles. The point slab extends 1.5 m each side of the center line, so a visible point may belong to a neighboring roof.

### Visual findings

The [review receipt](../../research/r1/ninth/height/rerender.json) identifies private candidate `472346d2d544dc1dc754f6b1810e493208492ea702bade29ac66e4d8728cf45a`. I reviewed contact sheets covering all 142 school and 163 library captures, reopening diagnostic sections, close views and selected plans at source size. After the transparency fix I compared every changed frame side by side with the earlier build. The remaining 249 captures matched byte for byte. Counts include repeats for recovery, selection changes and two surveys of the same geometry. The first interrupted library run is excluded.

**Overlay regression.** Switching from opaque points previously obscured the model in some overlays. All 26 changed school frames and 30 changed library frames are combined views. In the 2017 orbits, full-strength mint pixels (RGB 104, 215, 191) fell from thousands in 11 of 12 rotations per site to zero in every rotation. The earlier survey retains up to 146 such pixels per orbit, down from 9,493–21,534. Multiple overlapping points can still reach full color. Counts follow frame order within each survey and use exact RGB equality on the PNG canvases. The school recesses at 150° and the two high masses at the library are easier to read. Ground and trees still show through walls by design. The surface grids, section images and plan images have unchanged hashes. Both independent grid checks and all sampled section comparisons reproduced the earlier values.

**School.** Frames 019 and 084 at 90° give the clearest survey comparison. The slab crosses 3.18 m of higher terminal strip, 11.12 m of low projection, 15.03 m of main roof and 5.62 m of central rise. Both surveys show a small hump near the junction with the main roof that the flat 10.1 m study omits. Compare frame 110 with 111 to see the projection and two distinct recesses. Frame 029 at 150° entirely misses the low projection. The detached strip on the left of that section is a separate intersection of the same cut with the side wing. The 1924 source in 117 suggests a similar plan, while 120 shows an appreciable mismatch between the bright 1951 roof and the modern outline, particularly on the northern side. Neither establishes a historic height. Frames 103–109 reveal almost no façade cues. Mint ground samples and distant returns show through the solid in combined views.

**Library.** Frames 050–054 distinguish the high rectangular sections, lower arc and unsupported round cap. The 300° line samples 5.32 m at 29.1 m in one high section. Off-line returns from the other appear above the lower clay profile. In 130 and 131 at 45°, both surveys trace broad 9.9 m and 15.7 m plateaus and rise past the study near the entrance. The blue drum level remains well above the central returns. The 60 m study view in 121 is almost entirely blank wall. Original view 122 shows schematic steps. The notch near the top of 112 is a model boundary. None of these views verifies a door or an accessible route. In frames 132–139, the 1924 image lacks the later plan, the 1951 image suggests the inner curve and both long wings, and the later images permit finer comparisons around the arc. The plan crops the southern tip. Use the full roof comparison for that end.

**Decision.** Keep the roof comparison available as a private survey study. Use sections or points alone when checking a suspected surface. Require dated elevations or terrestrial observations to resolve the small school rise, library approach and vertical faces. Keep registration, historical geometry and human approval open.
