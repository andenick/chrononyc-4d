# R1Q · Four eye-level checks

**P.S. 61's main entrance faces north. The proposed front eye falls inside a dedicated children's area.** Keep it virtual. The Central Library plaza angle can frame the earlier synthetic portal, but the current volume study omits that detail. None of these views establishes a real observation route, historical access, registration or acceptance.

[Poses](../../research/r1/seventeenth/pilots/poses.json) · [Frozen expectations](../../research/r1/seventeenth/pilots/expect.json) · [Responses](../../research/r1/seventeenth/pilots/receipts.json) · [Grades](../../research/r1/seventeenth/pilots/profiles.json) · [Entrance](../../research/r1/seventeenth/pilots/portal.json) · [Candidate A](../../research/r1/seventeenth/pilots/frames.json)

## Camera geometry and independent checks

R1P C local metres east, north, up. Static 1.65 m eyes on an assumed plane, 55° horizontal at 720 × 480. I used the projected 2024 imagery, initial road queries and partial R1I coverage to choose positions. I froze the tests before the larger grade analysis and the new renders. The later [roadbed](https://data.cityofnewyork.us/d/i36f-5ih7), [curb](https://data.cityofnewyork.us/d/5xvt-8cbk) and [sidewalk](https://data.cityofnewyork.us/d/52n9-sdep) checks share mapping lineage.

| View | Eye XY | Aim XYZ | First wall in plan, m | Expected unclipped bounds, px | 2024 pixel edges touched | Center depth expected / observed, m |
|---|---|---|---:|---|---|---|
| bxFront | 65, 145 | 59, 88, 11.5 | 57.47 | −44, 39 to 689, 382 | Left | 58.315 / 58.314 |
| bxCorner | 5, 103 | 42, 80, 10 | 30.06 | 43, −140 to 713, 413 | Top | 30.604 / 30.569 |
| bkFront | −37, −84.5 | 4.2, −109.8, 10.5 | 49.92 | −30, −58 to 757, 395 | Left, top, right | 50.744 / 50.738 |
| bkWing | 42, −35 | 47, −89.8, 11 | 54.99 | −50, −10 to 885, 382 | Left, top, right | 55.773 / 55.760 |

Project outer-ring vertices at zero and full elevation (26.31 or 29.30 m). Compare the ideal optical axis with sample column 360 row 240, half a pixel off-axis. The largest depth difference is 35 mm at the oblique corner. No other served polygon reaches within 1.5 m of the eye-to-aim segments, even before date filtering. I extended the central rays since both frontal targets fall slightly short of the actual footprint. The corner ray reaches the school well before the chosen aim.

## Street records

* bxFront lies 25.08 m inside [Parks zone](https://data.cityofnewyork.us/d/4j29-i5ry) X010-06 and **5.98 m inside [dedicated children's area](https://data.cityofnewyork.us/d/j55h-3upk) DCA-0826**. It is 26.12 m from the nearest returned sidewalk. [Parks signs](https://data.cityofnewyork.us/d/hv9n-xgy4) 33211, 33212 and 33255 name Boxcar Playground, with chain-link mounting and combined playground/court hours of 7 am–6 pm November 1 through March 1 and 7 am–9 pm March 2 through October 31. Only 33211 uses X010-06. The others use the adjacent lake zone. All are over 26 m from the eye. The records cannot establish admission, the gate location or July 2024 rules. An empty [Forever Wild trail query](https://data.cityofnewyork.us/d/vjbm-hsyr) does not settle path access.
* bxCorner is 15.15 m outside DCA-0826. Both Bronx positions fall inside broad [event area](https://data.cityofnewyork.us/d/c5vm-g2dk) 1067. The [ramp](https://data.cityofnewyork.us/d/ufzp-rrqu) nearest bxCorner, 64823 at Crotona Park East and Charlotte Street, has a March 30, 2018 imagery date and lies 10.69 m away. [DCP](https://data.cityofnewyork.us/d/bsin-59hv) identifies BIN 2009865, BBL 2029390045, 1550 Crotona Park East, with 86.918 ft low grade and 94.318 ft floor (26.49 and 28.75 m NAVD88). Notes reference both successful measurement and construction. The low grade agrees closely with bxCorner across the street, without fixing the doorstep. [R1P](R1P_PILOTS.md) distinguishes the north entrance from opposite yard access.
* All three other eyes intersect mapped sidewalks. bxCorner, bkFront and bkWing lie 5.98, 7.96 and 2.64 m beyond mapped roadbeds. bkWing overlaps event areas 4474 and 1522. These polygons do not prove events. The closest ramps are 326908 at 9.74 m from bkFront and 325814 at 43.24 m from bkWing, both with October 7, 2018 imagery dates.

## Height challenge

I added 18 public NOAA LAZ packets plus one hierarchy response to [R1I](R1I_SIGHTLINES.md). Reuse is exploratory. No new blind holdout. Coordinates go from EPSG 6347 through longitude and latitude to the scene extent. Elevations remain NAVD88. Class 2 medians within 1.5 m follow, in metres with counts. Relative camera height adds 1.65 m and subtracts the earlier 2017 building reference (29.05 or 46.19 m). Negative means a ground plane placed at that reference would conceal the camera.

| Eye | 2013–14 · 4920 | 2017 · 9306 | 2017 relative height | 2017 first returns above aim / tested |
|---|---:|---:|---:|---:|
| bxFront | 28.84 (9) | 28.87 (60) | 1.47 | 322 / 610 |
| bxCorner | 26.42 (7) | 26.48 (60) | −0.92 | 0 / 120 |
| bkFront | 43.18 (12) | 43.22 (33) | −1.32 | 0 / 168 |
| bkWing | None | 44.12 (38) | −0.42 | 0 / 246 |

The earlier bkWing sample has just two points even within 3 m. Ground and class 1 first returns are reported every 5 m in a 3 m strip. For foreground checks use first returns within 0.75 m laterally, from 1.5 m to 3 m short of the nearer aim or wall. Relative to the earlier measured eye and nominal aim above the building reference, 58 bxFront points fall within 0.75 m vertically of the ray in 2017, six in 2013–14. The park-side dark crowns and these returns challenge an unobstructed view. Above-ray returns cannot identify objects or determine opacity. Stopping before the school excludes bxCorner's many high roof returns. At bkWing, 56 points rise above the lower ray aimed 2 m above datum. At bkFront the median rises from 43.26 to 46.41 m along the profile. A flat approach is untenable. Neither count resolves the vegetation or traffic on a 2024 day.

## Candidate A · visual review

I checked 24 sidecars, 120 hashed PNGs, six contact sheets covering all passes at all four dates, and the two full-size desktop captures. ID colors in the private diagnostic sheets are remapped to distinguish low numbers. The 2024 UI correctly marks a virtual position in the playground and distinguishes the February 1 inspection. July 1 model filters cannot date the aerial exposure. The targeted BIN is centered in 21 views. All three 1924 Brooklyn centers are empty. The launcher and counts are preserved in the candidate receipt.

| Control | Expectation | Image | Measurement | Possible confound | Decision | Limit | Next test |
|---|---|---|---|---|---|---|---|
| BX original | Rear too close | Blank wall with thin foreground | 6.902 m center | Single-height mass | Keep negative | No entrance detail | Yard section |
| BX front | North mass, edge crop | Both end returns, left cut | 343 left pixels | Shadow and branches | Virtual only | Restricted site | Public-side reference |
| BX corner | West face, cut roof | Bright west, dimmer north, pale context slivers | 391 top pixels | Neighbor eligibility | Retain | Grade omitted | Street section |
| BK original | Close obstruction | Plain curved face after opening | 6.805 m center | Portal absent | Keep negative | Different from R1P mesh | Dedicated mesh test |
| BK front | Portal framing | Curved blank wall | 481 top pixels | Proxy omits portal | Framing only | No door evidence | Entrance study |
| BK wing | Both sides clipped | Sloping top line | 30 top pixels | Foreground traffic | Retain | No full elevation | Longer setback |

* The Bronx overhead trace overruns the dark southern projection in 1924. In 1951 the northern line cuts through a dark band. The 1996 yard lacks the bright red and green 2024 treatment. The model masks stay constant across years at each position. The northwest angle shows the corner and changes in pale peripheral volumes, without evidence for actual bay details.
* In 1924 the earlier strip on the Flatbush frontage remains visible overhead while the target is withheld. bkWing shows no volumes and bkFront has isolated distant masses. From 1951 onward the target mask is constant despite the changed plaza between 1951, 1996 and 2024. Do not treat the missing 1924 volume as an empty site.
* I projected the R1P 1941 GLB's 1,760 bronze vertices independently, without rendering it in A. None project inside the prescribed eye. Twenty miss the old supplemental street view, with the upper edge at row −26. All fit at bkFront, x 306–415 and y 123–363. Keeping pitch fixed at the sampled 2017 grade moves it to rows 85–320. A projected vertex may still be occluded. The reserved detail expectation is **untested in the proxy**, which omits pylons, steps and grille.

## Offline replay

Run from the repo with laspy, lazrs, NumPy, pyproj, Pillow and Shapely 2.1+. Private local caches only. The first two permit attempts used an incorrect field and returned 400. Corrected multipolygon queries are retained. The ledger includes six discovery searches and four earlier city receipts. Credit NYC OTI, projected 2024 and historical aerials, CC BY 4.0, plus NOAA Office for Coastal Management and source partners per the [earlier receipts](../../research/r1/ninth/height/receipts.json). No imagery or point returns redistributed.

```sh
D=research/r1/seventeenth/pilots
python "$D/profiles.py" /workspace/scratch
python "$D/portal.py" /workspace/scratch
python "$D/frames.py" /workspace/scratch/r1q/a
```

## Candidate B · alternate mesh checks

[Results](../../research/r1/seventeenth/pilots/variants.json) · [Independent replay](../../research/r1/seventeenth/pilots/variants.py) · B launcher SHA-256 `0dc47cf7411a4e8354af59ce4ad417ea9bda144918200a1c2d75cadd1146a0e5`. Run `python research/r1/seventeenth/pilots/variants.py /workspace/scratch/r1q` with NumPy, SciPy, Shapely 2 and Pillow. Read-only review of both desktop captures and six full-resolution study surfaces. I checked all 24 A and B regular sidecars and their 240 image hashes, plus the six 2024 studies and their 30 images. All regular color, depth and ID images are unchanged. The cropped map and trace each change in 16 cases. All six 2024 study poses, camera matrices, record indices, aerials and traces match the B regular controls. The map continues to show the record outline.

| Pose | Signed map clearance A → B, px | Center depth A → pilot, m | Target mask IoU | Pilot cropping |
|---|---:|---:|---:|---|
| bxFront | 17.10 → 17.10 | 58.314 → 67.290 | 0.633 | None |
| bxCorner | 54.31 → 54.31 | 30.569 → 38.577 | 0.724 | None |
| BX original | −9.92 → 20.44 | 6.902 → 16.000 | 0.759 | Both sides and top |
| bkFront | −244.90 → 6.23 | 50.738 → 49.044 | 0.756 | Both sides |
| bkWing | −312.14 → 4.72 | 55.760 → 55.760 | 0.718 | Both sides |
| BK original | −63.84 → 8.61 | 6.805 → 2.679 | 0.852 | All edges |

Clearance measures the nearest record boundary to the 720 × 480 crop before stroke width. Negative values indicate clipping. B fixes all four cut outlines. At bkWing only 4.72 px remain before the edge. In both desktop screenshots the bottom explanatory paragraph continues below the visible panel. The map legend should keep identifying the traced geometry as the record throughout comparisons.

* **School.** The front and corner now show both stepped roof and pale base without clipping. The center recedes by eight to nine metres. Uniting every GLB triangle projected into plan gives 1,102.24 m² versus the fixed 1,523.97 m² outline, 330.16 m² extra and 751.90 m² missing (IoU 0.4164). This includes overhangs and says nothing about survey accuracy. The model's rear dark panel matches all 62,048 predicted pixels within 2 cm in the original view. All 2,400 front and 2,265 corner panel samples are behind nearer surfaces. **The R1P north entrance remains unresolved.** No enclosed zero-depth void was visible in these masks. These angles do not retest the R1P ledge repair.
* **Library.** The 1941 study in 2024 surroundings projects to 6,031.29 m² versus 5,821.66 m², 211.29 m² extra and 1.66 m² missing (IoU 0.9647). At bkFront the steps, flanking supports and dark grille are visible between pale curved wings. The wing view shows tall dark bays. The prescribed eye fills with the step and wall, with no portal. Neither wing nor prescribed eye projects a bronze triangle into frame.
* **Portal challenge.** I intersected pixel centers with the bronze triangles alone via perspective-correct reciprocal depth from the frozen pose. Of 12,115 projected samples at bkFront, 5,047 agree within 2 cm. For 6,907 the rendered depth is nearer by a median 61 mm, consistent with overlapping detail. A further 161 land farther back. Of 118 discrepancies over 10 cm, 100 lie on row 317 across the door transition. Treat those fine edges as unreliable for depth picks. The successful portal framing does not verify ornament, approach or accessibility.
* **Lighting limit.** The existing ordinary building meshes have nonzero source alpha on 48 brick and 252 iron vertices respectively. The diagnostic loader strips the source attributes and uses flat tints. The street shader has no window pattern or emissive pass. This comparison changes no material permissions, protected assets or dates. The earlier grade and playground restrictions remain in force.
