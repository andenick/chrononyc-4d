# R1H · Union Square pavilion and Astoria crossing

**The north pavilion has a raised, short-ridged hipped center over two lower wings.** A separate flight strip supports this roof study. On 468 interior returns, mean absolute vertical error fell from 3.392 m for a single flat roof to 0.158 m. Error rises to 1.373 m near the footprint edge. Keep the study optional. The data do not establish open arches, wall locations, canopy transparency, historic grades or a completed reconstruction.

## Camera anchors and dates

Coordinates use the [expansion inventories](../../research/expansion/) and their respective local UTM 18N origins, with east then north in metres. The study points are geometric centers.

| Target | BIN and BBL | East, north | Longitude, latitude | Chronology |
|---|---|---|---|---|
| V-MN-11 pavilion | 1016108 · 1008450002 | 40.7619, 68.5065 | −73.989919588, 40.736447154 | Parks construction 1929, alteration 1994. NPS attribution 1932. The centennial dedication was scheduled April 23, 1932. |
| V-QN-05 north · 33-01 31 Avenue | 4009053 · 4006250108 | 25.5529, 16.0109 | −73.921576406, 40.763724021 | Lot year 1900. Address supported by DOB 400369114 in 1993. |
| V-QN-05 south · 33-02 31 Avenue | 4008898 · 4006230038 | −1.2692, −28.9135 | −73.921900682, 40.763322355 | Lot year 1924. Keep the outline off at 1924. Modern DOB filings include December 19, 2023. |

Aim the paired Queens cameras at the midpoint (12.1418, −6.4513). For the nearer opposing faces, assess (17.8539, 3.1005) and (5.4375, −17.8487) as short-edge midpoints. Keep V-QN-11 centered on the crossing (0,0). These are distinct targets. The [earlier corner records](R1C_QN.md) and [door permits](R1E_ATLAS.md) do not locate entrances.

### Primary record challenges

- [NYC Parks Structures](https://data.cityofnewyork.us/d/n8q6-i44s) names M089-BLG0653 Union Square Pavilion, DOITT 235444. The Parks polygon centroid is 0.922 m from the footprint centroid. Its location text says 20 Union Square W, while the tax-lot join says 69 East 17 Street. Neither is a door. The dataset incorporates DoITT and planning data, so agreement does not supply an independent survey. Five M089 structures share a BBL. Two canopy entries are subway structures, and BIN 1089484 is a separate playground restroom.
- The [New York Court of Appeals, February 20, 2014, No. 17](https://www.nycourts.gov/ctapps/Decisions/2014/Feb14/17opn14-Decision.pdf), slip opinion pp. 2–3, identifies the colonnaded northern location, adjacent café in 1994–2007, renovation in 2008 and 2012 agreement for seasonal restaurant use with public seating. The opinion describes a proposed mid-April to mid-October season and broad termination rights. It cannot establish operation on either 2026 study date. Its approximate 3.6 acres conflicts with the modern M089 polygon total in [R1G](R1G_ATLAS.md). Do not adjust the boundary using this prose.
- [FCRC file 20128203932](https://data.cityofnewyork.us/d/7kc8-z939), M89-SB-R, distinguishes a seasonal café and a year-round satellite kiosk. Recorded dates run April 29, 2014 to April 28, 2029. [Parks Concessions](https://data.cityofnewyork.us/d/53m8-jdtg) m0890022 repeats unit 1943, showing permit end April 28, 2026 and contract end April 28, 2029. A further row m0890026 carries an end in 2099. Repetition, administrative endpoints and overlapping rows are insufficient to establish seating, continuous availability or a particular operator.
- [Historical Open Restaurant applications](https://data.cityofnewyork.us/d/pitm-atqc) 2457 at 33-01 (June 20, 2020) and 13146 at 3095 33RD ST (December 29, 2021) have the north BIN. Entry 5434 at 3105 33rd street (June 25, 2020) has the south BIN. The [inspection table](https://data.cityofnewyork.us/d/4dx7-axux) returns eight, four and seven rows respectively. Earliest IDs 3707 and 3682 are both dated July 8, 2020 on opposite sides. Treat the unhyphenated strings as source literals with explicit BIN support. Do not accept arbitrary reversed inputs.
- [Dining Out NYC](https://data.cityofnewyork.us/d/fpeh-f7ci) records 30-95 33 STREET licenses on the north BIN for roadway and sidewalk, issued May 1 and May 8, 2026 through the corresponding 2030 dates. The two locations coincide and sit 8.56 m outside that footprint. Historical [application coordinates](../../research/r1/eighth/atlas/dining.csv) miss their buildings by 11.73–19.82 m. Neither seating rectangles nor doors can be inferred. Municipal seating SL gives a June 11, 2013 bench on the block toward 34 Street. Parking meters are separate objects. A ramp survey dated March 16, 2018 includes negative lengths on 37801 and 37719. Reject those lengths.

## LiDAR evidence and independent strip

[Receipts](../../research/r1/eighth/atlas/receipts.json) identify 75 bounded public Entwine LAZ nodes and seven hierarchy responses covering two small windows. Cite OCM Partners via NOAA Office for Coastal Management, accessed December 27, 2026 UTC, [USGS CMGP Post Sandy NYC](https://www.fisheries.noaa.gov/inport/item/49891) 2013–14, layer 4920, and [NYC Topobathy](https://www.fisheries.noaa.gov/inport/item/64728) May 3–July 26, 2017, layer 9306. Acquisition windows differ from publication dates. LAZ time flags and apparent time ranges are inconsistent, so no individual flight day is assigned. Both source descriptions report no access constraints and warn of temporal change. These independent conclusions carry no agency endorsement.

The comparison uses the NOAA GEOID18 distribution in NAD83(2011) UTM 18N, NAVD88 metres, EPSG 6347 and 5703. Preserve the OTI local offsets on origins projected from longitude and latitude. This approximation lacks a site-specific datum tie. Ground reference is the median class 2 elevation up to six metres outside the footprint. Exclude withheld points, noise and overlap codes from exploration. [Roof samples](../../research/r1/eighth/atlas/roofs.csv) are class 1 first returns at least 1.5 m inside each outline. They may include trees, equipment and other obstructions.

| Building | Sandy ground / median return / difference in m | NYC 2017 ground / median return / difference in m |
|---|---|---|
| Pavilion | 13.19 / 19.02 / 5.83 | 13.26 / 19.01 / 5.75 |
| 33-01 | 12.54 / 19.59 / 7.05 | 12.53 / 19.645 / 7.115 |
| 33-02 | 12.66 / 23.12 / 10.46 | 12.65 / 23.13 / 10.48 |

**Model choice.** The [2 m profile](../../research/r1/eighth/atlas/profile.csv) uses a 0.6 m inset. With origin at the OTI pavilion centroid, x runs (0.877, −0.480) toward the southeast and y runs (0.480, 0.877). The 2017 center strip has median heights of 5.66, 9.94 and 5.69 m at x = −10, 0 and +10. At the middle, transverse returns decline toward both ends. Two local peaks near x = ±3, y = −4.5 remain unclassified.

The [frozen hypotheses](../../research/r1/eighth/atlas/profile.py) were set before scoring the separately flown strip. On 5.7 m wings compare a centered gable spanning ±5 m, a gable with the same extent as the hip and the hip itself. The hip has center (0.30, −0.85), half-width 4.2 m, y limits −6.25 to 4.4 m, ridge half-length 1.4 m, peak 10.15 m, slope 0.475 and minimum height 8.2 m. Scores use all qualifying first returns, without trimming outliers. The withheld sample for model comparison is Sandy **overlap class 17, strip 39**, outside the discovery sample of strip 38 and NYC 2017. LAS withheld-bit records remain excluded. An overlap flight shares survey processing and the reference ground. It is independent of fitting, with no independent datum check.

| Mean absolute error in metres | N | Flat | Proposed gable | Same-extent gable | Hip |
|---|---:|---:|---:|---:|---:|
| Interior | 468 | 3.392 | 0.251 | 0.213 | 0.158 |
| Central | 148 | 1.194 | 0.289 | 0.256 | 0.082 |
| North end | 46 | 1.487 | 0.511 | 0.544 | 0.071 |
| South end | 31 | 1.174 | 0.231 | 0.254 | 0.127 |

The [subsets](../../research/r1/eighth/atlas/holdout.csv) overlap. The north-end advantage persists when both models use the same extent. Even so, the two epochs cannot establish the 1932 or 2026 roof state.

### Actual v2 geometry and edge effects

I independently evaluated the exported hip array for BIN 1016108, SHA-256 `7035018b395005fd9d7f569aea3ddd967ba06844536c3086e935237e82a364fe` using compact JSON. Of 56 triangles, 20 have nonzero horizontal area. Their projected union and area sum agree at 75.6312 m², within the 239.9790 m² footprint. [Barycentric interpolation](../../research/r1/eighth/atlas/mesh_check.py) uses the highest intersecting triangle or the 5.7 m base. No interior sample in either survey differs from the analytic study by over 1 cm.

| [Exported roof](../../research/r1/eighth/atlas/mesh.csv) | Inset n / MAE m | Outer 0.6 m n / MAE m | Whole n / MAE m |
|---|---|---|---|
| Sandy strip 39 | 468 / 0.158 | 99 / 1.373 | 567 / 0.370 |
| NYC 2017 exploratory | 4,697 / 0.249 | 1,139 / 1.153 | 5,836 / 0.425 |

Outside the clipped outline, 41 Sandy returns in the raised rectangle have median relative elevation 8.40 m. The 398 later returns have median 8.475 m. These could include overhangs, relief or displaced edges. Keep them separate from model error and withhold outline expansion. A surveyed eave and wall trace would discriminate between the alternatives.

## Canopy and camera limits

In [38 modern point neighborhoods](../../research/r1/eighth/atlas/tree_checks.csv) I linked currently Full Forestry points to spaces and the latest matching closed inspection by GUID, retaining the inspection date. The test includes 29 Manhattan and nine Queens points within 33 m of each sample window's center. In a 2 m horizontal radius I measured first returns against median ground within 8 m. High returns exceed 3 m. Multiple indicates a high first return from a pulse that also had subsequent returns. The 90th percentile includes low first returns.

| Forestry ID | Local east, north m | Sandy / 2017 height p90 m | 2017 high / total | Check |
|---|---|---|---|---|
| MN 4186707 | 15.478, 47.305 | 18.23 / 21.31 | 327 / 328 | Pin oak record, inspection 31302087 Full and Fair July 15, 2026. 218 multiple returns. |
| MN 10768637 | 51.164, 71.650 | 9.03 / 9.52 | 298 / 312 | Elm near the pavilion, inspection 10705168 July 2, 2020. |
| MN 4186777 | 42.349, 59.079 | 8.82 / 9.59 | 293 / 330 | Japanese cedar, inspection 31313821 July 16, 2026, one day after the summer study. |
| QN 1395489 | 32.961, −13.551 | 14.14 / 15.13 | 191 / 191 | Pin oak, inspection 6600256 October 26, 2017. |
| QN 1395490 | 23.363, −7.753 | 14.38 / 15.08 | 192 / 192 | Similar vertical response. The latest linked inspection lacks both state fields. |
| QN 3348586 | 5.023, 17.793 | 0.10 / 4.49 | 33 / 117 | Only five early returns, no basis for absence or planting year. |

Look along the two Queens pin-oak positions when checking whether an evening line of sight can be assumed open. At MN 4186707 the measured upper envelope exceeds the modeled ridge height above local ground. The street census will miss interior park vegetation. Modern species and a return at the same map location do not establish an individual tree, canopy radius or leaf state. A tree within 2 m of a footprint, such as QN 1395474, can collect roof returns in this test. Preserve separate diagnostics and keep canopy simulation unverified.

## Visual comparison

I inspected private 176 × 176 crops from the earlier [NYC OTI study](../../research/r1/aerial/) at 2× nearest-neighbor magnification. Centers in the 1460 × 1520 Manhattan and 1323 × 1331 Queens frames were (780,638) and (689,681) respectively. In Manhattan a 1924 white band interrupts the lower portion and a dark rounded feature appears near the intended position. In 1951 an elongated mass crosses the light pavement. In 1996 and 2024 a warm-toned center and lighter wings are distinct, surrounded by dense foliage and much sparser visible foliage respectively. These later views support a differentiated roof mass. They cannot resolve the hip slope, material or a change date. In Astoria, open ground south of the intersection in 1924 gives way to closer-spaced roof patterns in 1951. Paired roof rows in 1996 and 2024 remain too ambiguous for a street entrance. Original 1924 and 1951 window errors exceed 6 m in both areas.

I also compared the supplied first and v2 Union Square 1320-wide desktop frames for July 15, 2026 at local solar noon. The first High camera is blocked by a plain foreground face and reports that obstruction. The v2 file named high actually shows the supplemental Detail camera. Both wings, stepped center and the outline of the upper roof are visible with the roof study enabled. Orange shading on the upper planes has low contrast at noon. An oblique light comparison is preferable for distinguishing the hip. This resolves access to the study only. A solid façade cannot predict shadows through a colonnade.

## Error and decision register

| ID | Domain | Gap | Specification | Rail | Track | Wave | Quantitative check |
|---|---|---|---|---|---|---|---|
| AH1 | Location | Shared tax lot | Select by BIN | Evidence | V-MN-11 | R1H | 5 Parks structures, 0.922 m centroid gap |
| AH2 | Roof | Single height | Keep hip optional | Geometry | V-MN-11 | R1H | 468 interior held-out points |
| AH3 | Edge | Outline and returns differ | Clip without inferring a wall | Geometry | V-MN-11 | R1H | 99 edge samples, 1.373 m MAE |
| AH4 | Vegetation | Unknown stem and lifecycle | Show evidence separately | Light | V-QN-11 | R1H | 38 positions, 0 crown fits |
| AH5 | Address | Geocoded point offsets | Keep aliases linked by BIN | Evidence | V-QN-05 | R1H | 5 records, 0 doors |
| AH6 | View | Occlusion | Keep supplemental camera distinct | Review | V-MN-11 | R1H | 0 historic views certified |

## Private replay and rights

[The audit directory](../../research/r1/eighth/atlas/) contains code and derived tables only. The first verification failed on absent roofs.csv. The completed local replay matched all six CSVs byte for byte. Run with NumPy, Shapely 2.1+, pyproj, laspy 2.7 and lazrs 0.9. ATLAS contains the private R1H responses named by receipt keys. FOREST contains the R1G TPMN and TPQN source packets. OUT is a separate private directory. LIGHT is the private v2 light.json. Without LIGHT the program regenerates only the five source comparisons.

```sh
python -B verify.py
python -B replay.py "$ATLAS" "$FOREST" "$OUT" "$LIGHT"
for f in *.csv
do
  cmp "$f" "$OUT/$f" || exit 1
done
```

The receipt list preserves successful hashes, exact URLs, UTC acquisition times and failed leads. ITEMMN and ITEMQN returned access denials and were dropped. Two incorrect case leads were excluded by title before using the court's monthly index. City data were used for internal verification under [NYC terms](https://www.nyc.gov/home/terms-of-use.page). NYC OTI imagery is credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A third-party hosted canopy service with redistribution restrictions was excluded. Neither that layer nor the citywide land-cover archives were downloaded. All study imagery, point packets, court document and application responses remain outside the checkout. No attribution, public release or community approval gate has been waived.

## Application challenge · rendered canvases

I verified each PNG against its frame manifest, checked the manifest against its browser receipt and visually screened the distinct images as contact sheets. The first Manhattan pass contained 119 PNGs, the revised Manhattan pass 123 and the first Queens pass 116. Across those 358 files there were 158 distinct PNG hashes. I inspected selected 900 × 560 originals at native resolution including the opening hip, flat alternative and wet-road counterexample. I checked full-page captures separately. Browser logs contain no errors and all three receipts retain `accepted=false`. These are agent checks of supplied captures.

### Manhattan

- The revised opening Detail at July 15, 17:00 local solar time separates the dark study from the lower wings better than the all-orange noon opening. View and date remain readable at widths 320, 390, 844 and 1320. The separate roof control and schematic warning are visible in the full-page captures. Mobile controls extend below the viewport. Replaying the final light payload returned identical hip vertices and all six audit tables.
- The High camera hits context in 48 of 48 captures in each run. The surrounding wall hides the subject across both seasons. Preserve this failed angle as a negative and use Detail for the shape comparison. Eye hits the correct record in all 48, but the solid front blocks sight through the colonnade. Winter darkness limits interpretation further. The July Detail with street crowns shows trees in the background while the area around the solid wings remains visually open.
- Oblique light exposes diagonal stripes on the flat wing and vertical stripes on the wall. The effect persists with the raised study off. For revised PNGs 000 and 106 the red channel across the right wing at zero-based y = 289, x = 602…764 ranges from 177 to 188 with roughly 27 px periodicity. For noon PNG 105 every sample there is 226. Recheck shadow sampling and bias against a uniform plane before interpreting relief or changes in cladding. Dark clay is a diagram color.
- Revised 109–120 add a flat comparison for each plan epoch. In 109 the 1924 band remains visible south of the target and 110–111 place a modern study over this area. The pavilion dates postdate the source. In 1951 the image cannot distinguish roof alternatives. In 1996 and 2024 the light flanks and darker center justify the shape comparison. The upper roof covers source pixels in both overlays. Score correspondence on the unshaded original.

### Queens

The center ray stays between buildings at the crossing, with no building hit. Metadata identifies the two subject outlines 212751 and 385197 as well as 454461 and 612465. The first Detail frame at 1320 and 390 shows three clear orange corners and only part of the fourth behind a foreground roof. Isolation in 052 and 105 recovers that fourth volume. Eye looks along the corridor and distinguishes bare trunks from July proxy crowns. It cannot locate a pot, dining enclosure, curb ramp or door. In the winter 09:00 rain test, PNG 026 shows a large white reflection over the lower right roadway. Exactly 16,175 of 504,000 pixels have all RGB channels at 255, compared with zero in dry PNG 024. Mask glare in comparisons and test wet-surface exposure separately. The forced summer snow option conceals the aerial, so it provides no pavement control.

The 1924 original 106 and 2026 plan over it in 107 are a hard negative. The current southern volume appears over the early source, and the 1924 lot year alone cannot establish that outline. In 1951 and the two later years, greater roof coverage does not establish survival of an individual building. Keep study and source dates on comparisons. An explicit plan caption stating that the models have a separate date and registration is unverified would reduce the risk of interpreting mixed-time captures as historic scenes.

### Cross-check of the tree proxy

For each of the 38 positions in the 2017 rows of [tree_checks.csv](../../research/r1/eighth/atlas/tree_checks.csv), I took the minimum Euclidean horizontal distance to a tree in the corresponding light payload. No Manhattan park position has a modeled stem within 5 m. The nearest distances for 10768637, 4186777 and 4186707 are 26.06, 41.29 and 55.28 m. In Queens all nine are within 0.001 m at the supplied rounding. This close agreement is consistent with shared coordinates. It gives no independent registration or survival check.

I evaluated [the viewer's July proxy](../../viewer/src/scene/Daylight.ts) using census diameter d in inches. The crown envelope in metres is bounded above by `1.65 + 3.43 × min(4, 0.85 + 6 × max(0.07, 0.0127 × d))`. A vertical height change Δh moves the unobstructed projection on level ground by Δh divided by the tangent of solar elevation. For Queens PNG 090 the elevation is 24.88548°. This illustrates sensitivity to substituting a local 2017 return percentile for the proxy envelope. It estimates neither a 2026 tree height nor a shadow error.

| Forestry / census | d | Proxy bound m | Local 2017 p90 m | Change in ideal reach m |
|---|---|---|---|---|
| 1395489 / 259796 | 19 | 9.531 | 15.130 | +12.07 |
| 1395490 / 259797 | 26 | 11.361 | 15.079 | +8.02 |
| 3348586 / 258062 | 2 | 6.006 | 4.488 | −3.27 |

The sign reversal rules out a simple universal height increment. A future control needs a dated crown extent, local grade, occluder checks and observed shadow endpoints at a known time. Do not assign the returns to individual trees or infer park access, seating or continuous sun from these views.

### Replay of the frame checks

Run [frame_check.py](../../research/r1/eighth/atlas/frame_check.py) with Python, NumPy and Pillow using the private revised light payload and the two capture roots. Each root has area subdirectories containing the PNGs, browser receipts and JSON manifests. The script checks first and revised Manhattan, first Queens and the second Queens pass when its browser receipt is present.

```sh
python -B frame_check.py "$LIGHT" "$FIRST_FRAMES" "$FINAL_FRAMES"
```

Manhattan frame indexes start with SHA-256 `36c1716d3616` and `cd4f648d420d`. The first Queens index starts with `254ac40e5216`. These identify the render batches used above. I also checked that the later private release HTML includes the added model year and separate aerial date warning. That check concerns source text only.

The second Queens pass, index `bd8a93d76d33`, matched the first in all 116 canvas hashes. The only changed per-frame metadata field was `school`. The opening and 320, 390 and 844 layouts matched byte for byte. The pause screen now specifies survey models in the area, avoiding a count of supposedly visible trees. Both pause screens show disabled controls and an interruption message. In all four batches the restored canvas matches the pre-loss hash. That brings the combined audit to 474 frames, still 158 distinct PNGs.
