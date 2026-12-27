# R1I · Street edges, crossings and level checks

**Keep the original sight lines as tests.** The Astoria eye and the Union Square 38 m experiment fall inside mapped roadbeds. All three Brooklyn Library low positions lie within one public plaza polygon, which can include steps and planters. The Bronx eye falls on the mapped right-of-way sidewalk. None of those results establishes safe access, a historic viewpoint or even a level standing surface.

## Evidence and use

The [primary plan](../../research/r1/ninth/streets/protocol.json) preceded acquisition. Separate [crossing and plaza](../../research/r1/ninth/streets/supplement.json) and [elevation](../../research/r1/ninth/streets/level-plan.json) plans followed first inspection. The later tests are diagnostic. No material here authorizes release.

* NYC Office of Technology and Innovation (OTI), [curbs](https://data.cityofnewyork.us/d/5xvt-8cbk), [sidewalks](https://data.cityofnewyork.us/d/52n9-sdep), [roadbeds](https://data.cityofnewyork.us/d/i36f-5ih7), [elevations](https://data.cityofnewyork.us/d/9uxf-ng6q) and [public plazas](https://data.cityofnewyork.us/d/ue2e-9jm2). The [capture rules](https://github.com/CityOfNewYork/nyc-planimetrics/blob/master/Capture_Rules.md), [preserved hash under rules](../../research/r1/sixth/pilots/receipts.json), identify March 16, 2022 imagery for the Bronx, March 18 for Manhattan, March 16 and 30 for Brooklyn and Queens. The update ended October 2023. April 2024 publication metadata does not date every feature. The process can retain older geometry.
* NYC Department of Transportation (DOT), [pedestrian ramps](https://data.cityofnewyork.us/d/ufzp-rrqu), 2021 historical release, local survey dates March 2018–May 2019. The [raised](https://data.cityofnewyork.us/d/uh2s-ftgh), [enhanced](https://data.cityofnewyork.us/d/6ax4-q5k4), [leading pedestrian interval](https://data.cityofnewyork.us/d/xc4v-ntf4) and [accessible signal](https://data.cityofnewyork.us/d/de3m-c5p4) inventories describe specific programs. Only the ramp markers enter this overlay. These data do not establish markings or sidewalk gradients. No lamp locations or lighting models enter it.
* [Primary receipts](../../research/r1/ninth/streets/receipts.json) and [supplementary receipts](../../research/r1/ninth/streets/supplement-receipts.json) pin 97 successful responses including five official dictionaries. All ten datasets identify an official city publisher. Agency metadata supplies no dedicated license ID. I found no published prohibition on using the city datasets for an offline private factual comparison. [NYC Open Data](https://www.nyc.gov/opendata/get-started/what-is-open-data-) describes open-by-default sharing and links to [Title 23 chapter 5](https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-216807). The [code transcription](https://nycadmincode.readthedocs.io/t23/c05/) §23-502(d) addresses registration, licensing and restrictions, and allows the City to require source, version and changes for public applications. §23-504 disclaims reliability. The city-linked code page delivered the chapter heading only and its [2012 appendix](https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-204565) omits consolidated provisions. I could not verify today's complete statutory text through that source. The [terms audit](../../research/r1/ninth/streets/terms.json) retains failed leads including a redirect, a 404, a 403, the unrelated next chapter and two HTTP 200 responses containing only an invalid parameter notice.
* Preserve agency credits, dates, changes and absence of City endorsement. Recheck before any public use. [NYC.gov terms](https://www.nyc.gov/main/terms-of-use) separately reserve site intellectual property and marks. Do not apply CC0 or the aerial license to the vectors. [OTI aerials, CC BY 4.0](R1B_TILES.md), privately cropped and projected, carry separate credit. [Ground returns](../../research/r1/ninth/height/design.json) are separate NOAA Digital Coast surveys. Raw responses, worksheets, imagery and build GeoJSON stay outside the repository. No deployment, public link, contacts or Drive transfer.

## Reconstructing the checks

Each of 40 spatial queries matched its separate count and stayed below 1,000 rows. At the [fixed centers](../../research/r1/eighth/light/observations.json), I queried the geographic envelope of a 284 m square, then clipped the geometry to ±140 m in a local WGS84 azimuthal equidistant projection. East is positive x, north positive y, true bearings run clockwise from north. Keep WGS84 longitude first in files. All emitted parts passed a round trip under 1 cm. This tests computation, without estimating survey error. Supplementary plaza inclusion and signal distances use the returned original geometries. A corner of the square may exceed 142 m radial distance.

[Output hashes and exceptions](../../research/r1/ninth/streets/outputs.json) cover 1,042 primary source records, 707 clipped parts and points, with another three [plaza records](../../research/r1/ninth/streets/details.json). A multipart source can split during clipping. Join with area, dataset, source ID, geometry digest and part index. ID zero repeats and Queens roadbed IDs 10350000662, 10350002788 and 10350002545 occur on multiple geometries. Preserve rings and gaps. No fitting, topology repair, displacement or copying masks into historical geometry.

| Area | Curb lines | Sidewalks | Roadbeds | Plazas | Spot heights | Ramp points on sidewalk / total | Negative lengths | Median curb offset, m | Curb near sidewalk boundary |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Charlotte | 30 | 13 | 10 | 0 | 77 | 28 / 28 | 28 | 0.770 | 100% |
| Library | 42 | 14 | 17 | 2 | 66 | 34 / 45 | 35 | 0.694 | 52.511% |
| Union Square | 71 | 21 | 19 | 1 | 69 | 29 / 47 | 34 | 0.619 | 66.810% |
| Astoria | 42 | 10 | 26 | 0 | 24 | 36 / 36 | 34 | 0.751 | 100% |

[Measurements](../../research/r1/ninth/streets/results.json) compare union boundaries within 0.25 m, omitting a 1 m outer margin. The roadbed boundary matches every tested curb segment within this threshold. Roadbed and sidewalk overlap area is zero throughout. Shared OTI compilation limits independence. Curb 225000 and pavement edge differ at driveways. Roadbed 350000 and intersection 350010 follow the roadway definitions in the dictionary and capture rules, despite generic catalog wording about railroads. T-junctions can lack an intersection polygon. Sidewalks 380000 and 380010 cover right-of-way and interior paths, respectively. Unmapped spaces can include hard surfaces. Three Union Square ramp points fall in the roadbed. Do not snap them. Brooklyn sidewalk 19380004262 self-intersects outside the clip. The entire source stays excluded. A separate diagnostic intersection of the uncorrected source yielded a locally valid 915.247 m² fragment containing zero ramp points, so it cannot explain the 11 misses.

## What the comparison establishes

* **Astoria, 33 Street and 31 Avenue.** The target lies in 350010, 8.522 m from the nearest mapped curb. The original eye at 300°, 24 m is 6.045 m inside the roadbed relative to that edge. The alternate 90°, 16 m projects onto 380000, 3.021 m from a curb. Eight [R1C controls](R1C_QN.md) from March 16–17, 2018 still fall two apiece in the four matching sidewalk polygons, 0.660–1.057 m from the mapped curb. All eight lengths are negative. The 1924 south wedge is largely open, the 1951 building rows and pale edges are blurred, and by 1996 both sides appear more enclosed. Pale repeated transverse marks visible in 2024 are consistent with crossing paint. No stripe count, continuity, width, hardware position or 2026 condition follows. DOT's leading interval on September 29, 2025 is at **35** Street, 159.08 m from the target. Do not transfer it to **33** Street. Keep 2025 lane changes and [2026 dining licenses](R1H_ATLAS.md) separate from the 2022 compilation.
* **Union Square.** Camera 30°, 38 m falls on 350000, 2.727 m beyond the closest curb, 13.467 m from a mapped sidewalk and 52.346 m from the only mapped plaza in this query. The 30°, 27 m inset and 45°, 30 m eye lack a sidewalk or plaza match in these layers. The hardscape visible around the pavilion is more extensive than the public plaza inventory. [Separate evidence](R1I_SIGHTLINES.md) addresses North Plaza. The overhead study is only 0.148 m from the curb and ambiguous. The 1924 white band, 1951 blur, 1996 canopy and clearly changed 2024 paving argue against treating the modern surfaces as a historical template. The leading interval of September 16, 2010 is at Union Square West and East 16 Street.
* **Brooklyn Central Library.** OTI plaza 19600000008 covers the 40, 60 and 72 m positions, respectively 1.245, 6.580 and 1.339 m from its perimeter. Its capture rule includes stairs and planters. The 1924 camera faces a radically different site, 1951 already shows a curved frontage, 1996 has a light stepped apron and 2024 includes contrasting dark elements. The 2022 plaza follows the broad modern frontage. It cannot supply a 1941 stair count or threshold height. The original eye collision remains [documented](R1I_SIGHTLINES.md). None of the four DOT crossing programs provided a hit in this window.
* **Charlotte Street.** The 180°, 65 m eye falls on sidewalk 380000, 2.990 m from the curb. The 195°, 106 m high study is beyond the lower plan edge. A dark road north of the school remains visible in the early views. Shadows cross the modern curb line. The yard's modern markings and changes west of the school make the 1996 and 2024 frames materially different. [CP22304](R1F_PILOTS.md) closed part of the legal street effective February 1, 1974. Do not infer a continuous public route in 1977 from modern pavement. DOT lists leading intervals on May 12, 2020 at Boston Road and Charlotte Street and at Boston Road and East 172 Street.

There were no raised or enhanced program hits in the four envelopes. Accessible signal records at East 172 Street and Boston Road on November 18 and at Union Square West and East 15 Street on November 5, 2026 postdate the July 15 study. These inventories cannot disprove an ordinary crosswalk or establish a pedestrian route.

## Ground-height test

The portal's generic elevation description concerns buildings. The dictionary and OTI rules distinguish code 300000 for spot elevations along street and interior path centerlines. The rules specify feet and NAVD88. In particular, values in the 2022 compilation can survive from older updates. They are unsuitable as curb heights. I used a US survey foot of 1200/3937 m for this diagnostic. An international foot changes these local comparisons by less than a millimetre. A historical street datum or ellipsoid height is not interchangeable with NAVD88.

For [each spot and survey](../../research/r1/ninth/streets/levels.json), take packed ground returns in a 1.5 m radius and require five. Add back the packet's local survey base, then subtract this median from the OTI level in metres. Flag absolute differences over 0.25 m or local 10–90 percentile spread over 0.20 m. Counting every spot in the 280 m square leaves 431 of 472 pairs without enough samples, largely due to the smaller point windows. These are missing, never zero. Of 41 supported pairs, 13 trigger review.

| Area | NYC 2017 supported / flagged | Median absolute difference, m | Post Sandy supported / flagged | Median absolute difference, m |
|---|---:|---:|---:|---:|
| Charlotte | 3 / 0 | 0.121 | 3 / 0 | 0.081 |
| Library | 7 / 3 | 0.230 | 6 / 4 | 0.292 |
| Union Square | 7 / 2 | 0.149 | 5 / 2 | 0.087 |
| Astoria | 5 / 1 | 0.046 | 5 / 1 | 0.068 |

Queens 10300041784 is 0.921 m from the crossing center. Its 40.96 ft is 0.015 m below 49 local 2017 ground returns by median, 0.075 m below 11 earlier returns. At 10300041391 the differences reverse to +0.270 and +0.250 m. The first visible Manhattan mark 12300035397 is 0.694 m below the 2017 median. Median difference mixes changing surfaces, plan updates, coordinate error, centimeter quantization and survey classification. Do not calibrate the viewer from it.

## Independent screen review

I inspected the [16 earlier source frames and eight initial wide and phone captures](../../research/r1/ninth/streets/frames.json). I then compared the [final private captures](../../research/r1/ninth/streets/render.json) for packet 765436c and app 472346d2. The 144 PNGs inspected include 16 exact source matches, 16 maps, 78 cycled spot marks, four taps and 30 Original and 2017 combined pose views. Contact sheets stay private. All four final 320 px layout captures also show the first spot's identifier, height, units, previous and next buttons and credits without clipping. This is a screenshot review, not a physical device test.

| Area | Gold centers per map fully inside | Cycled spots | Largest cyan center offset including tap, px | Original and combined views |
|---|---:|---:|---:|---:|
| Charlotte | 9 | 14 | 0.2231 | 6 |
| Library | 10 | 20 | 0.2225 | 8 |
| Union Square | 27 | 33 | 0.2436 | 10 |
| Astoria | 24 | 11 | 0.2345 | 6 |

The independent check projects WGS84 into a true-north 220 m plan at 900 × 560. All 280 in-frame ramp centers sampled gold on the maps with the camera and levels off. Every selected cyan ring's color centroid was under one pixel from prediction. The outer dark stroke can lose about two pixels at the extreme left in Charlotte and Union Square. At phone width, Astoria ramp 37741 is only about six display pixels from the alternate camera. Its line can mask a mark. Disable Camera and Surveyed spot heights to compare the paired gold dots. The circles locate survey records and cannot convey ramp width.

The Bronx original study separates the two side projections and central school volume. The low view cuts across its walls. The library's schematic steps appear in Original but frontal views can be nearly solid brown. In Manhattan, the original high frame is mostly gray obstruction while the east study shows the pavilion. In Queens the high view includes the four corner models with some foreground obstruction. Street views show blocks and point returns but lack curb, paint and aperture geometry. Improving plan agreement does not resolve these visibility or reconstruction failures.

## Opacity regression and rerender

The earlier app 7e0a6ba could show opaque survey points in Overlay after switching modes. The revision 472346d2 recompiles the point material when transparency changes. I compared [all 629 matched traces](../../research/r1/ninth/streets/opacity.json) and inspected every changed pair in private contact sheets. Exactly **115 overlays** changed, 26 Charlotte, 30 Library, 31 Union Square and 28 Astoria. All 514 other traces were byte-identical, including the 144 reviewed above. I rechecked all 16 plan views visually and repeated the projected point tests. The captured camera parameters, geometry buffers, full-page layouts, pause view and recovery pairs stayed stable. Neither run recorded a browser error.

Across the changed pairs the revised points obscure less of the school wings, library walls, pavilion and Astoria corner volumes. Dense canopy and foreground returns can still obscure the surface, and Overlay deliberately shows returns through walls. This mode cannot prove an unobstructed sight line.

For a single mint return over dark background, the expected RGB changes from (104, 215, 191) to (59, 121, 116) with 47% opacity and (83, 171, 156) with 75%. The eight 150° NYC and 330° Post Sandy samples each had 1,618–12,124 formerly opaque mint pixels now matching that prediction exactly. The check uses half-up channel rounding because green 170.5 rounded to 171 in this browser. A preliminary round-to-even check predicted 170 and failed. The sample does not estimate opacity at all overlapping or antialiased pixels.

## Error and decision log

| ID | Location | Failure | Evidence | Cause | Change | Retest | Remaining limit |
|---|---|---|---|---|---|---|---|
| S1 | BX and BK | Wrong R1H detail distances in first calculation | Original pose vectors | Manual transcription | Restore 106 m and 112 m respectively | Check every prior pose within 1 cm | No change to R1I camera positions |
| S2 | BK | Sidewalk ring crossing | 19380004262 | Source topology | Exclude whole row | Local diagnostic contains zero ramp hits | Missing sidewalk areas |
| S3 | BK | Low cameras initially lacked a surface type | 19600000008 | Plaza is a separate dataset | Include distinct plaza geometry | All three inside | Stairs and entry unresolved |
| S4 | MN and QN | Two near-ground camera labels could imply safe access | 350000 contains both | Camera definition ignores traffic | Retain as adverse examples | 2.727 and 6.045 m to curb | Access unverified |
| S5 | All | 131 negative lengths | DOT source fields | Survey encoding unresolved | Use points only | 156 clipped locations | No dimensions |
| S6 | QN | Signal could be linked to wrong intersection | 35 Street record | Same avenue | Reject transfer to 33 Street | 159.08 m separation | Other controls unknown |
| S7 | All | Spot heights disagree with ground | 13 review flags | Different sources and epochs | Withhold surface fit | 41 measurable pairs | Large unsampled areas |
| S8 | All | Map symbols can hide neighbors | 320 px and edge shots | Scale and overlap | Use independent visibility controls | 280 centers checked in uncluttered maps | Touch precision unverified |
| S9 | All | Overlay retained opaque returns after a mode switch | Same poses and packet in both builds | Stale point shader | Recompile after transparency changes | 115 changed overlays and eight color probes | Transparency cannot validate occlusion |

## Replay

Use a private cache outside Git, Python with assertions enabled, pyproj 3.8.0, Shapely 2.2.0, NumPy, Pillow and requests. The first three reads require network access on a fresh cache. Preserve the original receipts. Changed live bytes require a separately reviewed snapshot. The remaining checks use the pinned private inputs. Compare stdout files against their namesakes here. The last four checks require prior R1H and R1I builds and browser captures. The opacity comparison additionally needs the previous HTML and test directory under the private opacity folder.

```bash
d=research/r1/ninth/streets
s=/workspace/scratch/r1i-streets
p=.venv/bin/python
$p "$d/acquire.py" "$s"
$p "$d/supplement.py" "$s"
$p "$d/terms.py" "$s"
$p "$d/extract.py" "$s" > "$s/outputs.json"
$p "$d/check.py" "$s" > "$s/results.json"
$p "$d/details.py" "$s" > "$s/details.json"
$p "$d/inspect_frames.py" "$s" ../scratch/r1h/final/frames ../scratch/r1i/first > "$s/frames.json"
$p "$d/levels.py" "$s" ../scratch/r1i/out/packet.json > "$s/levels.json"
$p "$d/render.py" "$s" ../scratch/r1i/out ../scratch/r1i/test > "$s/render.json"
$p "$d/opacity.py" ../scratch/r1i > "$s/opacity.json"
for f in outputs results details frames levels render opacity; do cmp "$d/$f.json" "$s/$f.json"; done
```
