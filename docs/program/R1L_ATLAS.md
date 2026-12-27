# R1L · Six frontages in one Union Square photograph

**A 1910 publication shows a multi-story front at 39 Union Square West. The present low proxy cannot stand in for it.** A separate elevation check supports a lower street front at 41 than its current single extrusion implies. Keep the split study confined to the modern private comparison. The historical dimensions, occupancy, exact camera and all public release decisions remain open.

## What the image establishes

I inspected the original [De Leeuw plate, printed p. 312, scan n313](https://archive.org/download/bothsidesofbroad00dele/page/n313.jpg) of *Both Sides of Broadway, from Bowling Green to Central Park, New York City*, New York, De Leeuw Riehl, 1910. The caption explicitly spans 31–41 between Sixteenth and Seventeenth and names the bank first. On the left, the tower has a narrow three-bay face, large projecting cornice and columned base. Next is an ornate narrower tower with domed top. Two lower buildings have a small pediment and ornate parapet respectively. The fifth has three bays, signs and awnings on multiple levels. The last has a flag, a row of round-headed upper openings and a long return down the side street. The light upper wall **behind** the lower fronts is not their parapet.

The original photo is a printed halftone. The year dates the book, not a shutter release. The caption calls no. 37 vacant. The plate shows a standing building. A text vacancy cannot establish physical absence. The [neighboring photo, n309](https://archive.org/download/bothsidesofbroad00dele/page/n309.jpg) covers the previous block. Use [LP-1537 and the older plan](R1C_MN.md) to separate the earlier bank at 29 from the tower at 31. The same caution applies to the **Union Square Savings Bank** at 20 Union Square East. Its identity and 1955 extension are distinct. I found no admissible photograph isolating that bank in the pages reviewed.

The [modern scene addresses](../../research/r1/twelfth/atlas/results.json) below are correspondence hypotheses. I read x divisions just over the pavement and a ground-to-main-cornice rise near each center on the unaltered 2331 × 1819 page. The origin is the upper-left outer edge. [Measurements](../../research/r1/twelfth/atlas/fronts.json) exclude the dome and poles from the main roofline. The image ratios are perspective-dependent. The model ratio is the inventory height divided by the plan width facing Union Square West. These ratios support a visual check only.

| No. | Current BIN | Year field | Scene H / width, m | Photo x interval | Rise px | Photo H/W | Scene H/W | 2017 front median, m |
|---|---|---:|---|---|---:|---:|---:|---:|
| 31 | 1078701 | 1902 | 60.71 / 9.17 | 445–616 | 1402 | 8.20 | 6.62 | 60.41 |
| 33 | 1016085 | 1893 | 50.91 / 9.15 | 616–783 | 1013 | 6.07 | 5.57 | 51.43 |
| 35 | 1016086 | 1900 | 18.81 / 9.79 | 783–978 | 515 | 2.64 | 1.92 | 19.30 |
| 37 | 1016087 | 1910 | 23.84 / 9.14 | 978–1202 | 673 | 3.00 | 2.61 | 24.36 |
| 39 | 1016088 | 1974 | 5.10 / 9.10 | 1202–1428 | 669 | 2.96 | 0.56 | 5.20 |
| 41 | 1016089 | 1920 | 60.45 / 9.04 | 1428–1716 | 1197 | 4.16 | 6.69 | 42.71 |

At 39 the apparent rise is almost the same as 37. Allowing ±12 px at each horizontal division and ±20 px at each height endpoint gives 2.52–3.51 at 39, versus 0.56 modern. The camera, wall setbacks and additions remain uncontrolled. At 41 the corresponding range is 3.71–4.69. The later year fields for 39 and 41 cannot prove a historical gap. The [King page, n72](https://archive.org/download/kingsviewsnewyor00king/page/n72.jpg) top image, printed p. 55, labels Bank of the Metropolis, Decker and Hartford in order at left of center. Its [1906 cover](https://archive.org/download/kingsviewsnewyor00king/page/n10.jpg) carries a 1905 credit. De Leeuw's caption also names Hartford. The two publications establish an early named frontage. Continuity of the exact current tower or rear addition is unresolved.

## Independent control on the modern height

I fixed the street sample before reviewing returns and the [two-zone challenge](../../research/r1/twelfth/atlas/study.json) before retrieving new check nodes. NOAA [9306](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9306/ept.json) and [4920](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/4920/ept.json) are distinct acquisitions sharing an archive and transformation. Both specify NAD83(2011) UTM 18N, EPSG:6347, NAVD88 metres, EPSG:5703, GEOID18 distribution. The nearby samples' adjusted GPS times span May 2017 and August 2013 to March 2014 respectively. These windows do not date construction. As in [R1H](R1H_ATLAS.md), subtraction of the scene UTM 18N origin approximates local XY. There is no independent surveyed datum tie. Do not transfer this sub-metre detail to historical locations.

I excluded withheld points and took class 1 or 6 first returns within the middle half of each frontage and 1.5–7.5 m behind it. Local grade comes from class 2 returns 2–12 m outside and up to 2 m past either frontage end. The 41 center strip remains near 42.6 m above ground until the 52–54 m band. The next bands rise into the 60s. I split the existing polygon at 53 m inward, normal to the street face, kept 60.45 m at the back and used 42.6 m at the front. This uses the existing silhouette in plan. It cannot resolve stairs, equipment, balconies or intermediate terraces.

[Results on the earlier 4920 acquisition](../../research/r1/twelfth/atlas/score.json) use first returns across the polygon. The 1.5 m inset measures distance from the exterior perimeter only. The split line itself gets no exclusion band. Absolute errors below use metres, with signed median taken as model minus observation.

| 41 test region | Returns | Existing MAE | Split MAE | Split median | Split nearest-rank p95 | Within 2 m |
|---|---:|---:|---:|---:|---:|---:|
| All | 2,213 | 22.169 | 9.799 | 1.63 | 37.94 | 38.5% |
| Exterior edge band | 1,270 | 28.231 | 15.808 | 13.33 | 42.55 | 17.5% |
| Inset | 943 | 14.005 | 1.708 | 0.00 | 5.39 | 66.7% |
| Inset front | 695 | 18.020 | 1.335 | 0.03 | 4.18 | 75.5% |
| Inset rear | 248 | 2.753 | 2.753 | −2.60 | 11.04 | 41.9% |

This clears the predeclared private diagnostic threshold of 100 front and 30 rear inset returns and a 50% reduction in inset MAE. The large edge failures are material. A first return can hit a wall or obstruction. Do not infer a particular setback boundary from this result. For 39, the unchanged 5.10 m proxy has 0.333 m MAE over 585 inset returns and 13.328 m over its 293 edge returns. The high whole-polygon tail in 2017 is unsafe evidence of a rear tower. Neighbor contamination is plausible.

## Camera and competing photographs

The 31 street face runs from (−33.0136, 90.2989) to (−28.6743, 98.3760) in local metres. Its unit outward normal is (+0.88092, −0.47326). The last corner of 41 is (−8.4184, 139.9552). I tested [three viewpoints](../../research/r1/twelfth/atlas/sight.json) against R1I surface polygons and the full private R1K scene. The initial (74.5,98) is in a roadbed. At (76,116), sight lines intersect BINs 1016130 and 1016131. At **(80,107,1.65)** the observer falls on a mapped sidewalk. Rays to 5%, 50% and 95% of each street width miss other positive-height BIN polygons. With a 55° horizontal field, aim (−21,115,29) at 960 × 640, those samples span approximately x263–749 and y24–587 from base to proxy roof. Level aim will crop roofs. This screens foreground massing only. Trees, poles, terrain and pedestrian access remain unresolved. No camera fit or simulated historical match.

[Frame ledger](../../research/r1/twelfth/atlas/frames.json) distinguishes the plate in the private viewer from unused comparisons.

- [Rand McNally, 1898, p. 115](https://archive.org/download/greatnewyorkillu00rand/page/n120.jpg) places the Washington statue inside a fenced island. Rails curve at right. The caption explicitly looks northwest from Fourth and 14th. The [1899 reprint](https://archive.org/download/greaternewyorkil00rand/page/n128.jpg) has the same streetcar and pedestrians. Count one exposure. King p. 55 shows a different profile with the separate enclosure still visible. These support the [earlier island interpretation](R1J_ATLAS.md). Neither registers the site.
- The [17th Street view](https://archive.org/download/bothsidesofbroad00dele/page/n314.jpg) shows a carriage and ornate standard, trees and a long low roof. Do not identify the present pavilion by that silhouette. Four [1903 film thumbnails](https://archive.org/details/loc-film-94500023-broadway-union-square-new-york) show streetcars, tracks and awnings but no defensible individual target position.
- **Astoria.** I inspected four pages of the 1920 Queens Chamber volume and four from the 1908 borough history. [Pages 73–74](https://archive.org/download/queensboroughnew01cham/page/n81.jpg) distinguish completion by January 1915 from operation in February 1917. The station image is explicitly Broadway at Second Avenue. The paired 1879/1889 viaduct views on [p. 76](https://archive.org/download/queensboroughnew01cham/page/n83.jpg) are explicitly **89th and Columbus in Manhattan**. The housing row on p. 78 concerns the Liberty Avenue extension. The 1908 institutional photographs lack the target street pair. Two 33rd Street image hits concerned Astoria, Oregon. No new admissible street photograph establishes either requested Queens frontage. Keep the 1924 holds and modern address aliases unchanged.

## Rights and reproducibility

The [source log](../../research/r1/twelfth/atlas/receipts.json) records 73 requests or preexisting receipts, 70 successful bodies, two Library of Congress HTTP 403 responses and one missing rights page. Those failures establish no authorization. The only included JPEG is **DE313**. The [specific Columbia copy](https://archive.org/metadata/bothsidesofbroad00dele) gives New York publication in 1910. The [publisher's printed notice](https://archive.org/download/bothsidesofbroad00dele/page/n232.jpg) claims copyright on the book. That historic copyright has expired under the [U.S. publication term](https://guides.library.cornell.edu/copyright/publicdomain). The Internet Archive item and Durst collection records list no additional image restriction. This is a U.S. public-domain assessment for a faithful page scan used privately, with no CC0 assertion. Preserve the printed credit and source link. No other image or raw elevation file is checked into the repository. NOAA data support factual internal diagnostics only.

The initial offline check failed for absent frame evidence. Use Python 3.12 with NumPy, Pillow for visual review, Shapely 2.1+, pyproj, laspy and lazrs. From the checkout root let S be the private scratch directory containing the unchanged caches. Run without optimization.

```sh
A=research/r1/twelfth/atlas
P="$S/r1k/e/pack"
M="$P/review/union_square/scene.json"
python -B "$A/check.py" "$S"
python -B "$A/fronts.py" "$M" "$S/r1l-atlas" "$S/r1h-atlas" | cmp - "$A/results.json"
python -B "$A/holdout.py" "$M" "$S/r1l-atlas" "$S/r1h-atlas" | cmp - "$A/score.json"
python -B "$A/sight.py" "$P" "$S/r1i-streets" | cmp - "$A/sight.json"
```

## Decisions

| ID | Target | Risk | Control | Decision | Residual | Next evidence | Status |
|---|---|---|---|---|---|---|---|
| L-A1 | 31 | Confusing banks | Printed caption + LP-1537 | Use west frontage | Exact shutter date | Dated exposure | Study |
| L-A2 | 33 | Turret read as whole roof | Separate crown | No flat historic inference | Tower shape | Surveyed sections | Held |
| L-A3 | 37 | Vacancy treated as absence | Visible façade | Keep record conflict | Use dates | Directories and permits | Open |
| L-A4 | 39 | Backdating a low replacement | Six-face sequence | Suppress modern form for 1910 | Transition date | Demolition and completion records | Held |
| L-A5 | 41 | False full-height front | Independent flight | Modern split study only | Rear and edge errors | Surveyed profile | Study |
| L-A6 | Park | Duplicate photograph | Reprinted exposure | Count once | Geolocation | Dated plan | Open |
| L-A7 | Astoria | Misassigned station | Original captions | Exclude | No corner photo | Authorized direct frontage image | Held |
| L-A8 | View | Roadway or obstruction | 18 sight lines | Sidewalk candidate | Canopy and grade | Site survey | Open |

## App challenge · private B capture

I reviewed [the app capture runner](../../scripts/qa_r1l_street.py) and the desktop shots for compact build SHA-256 `4975077a0664529cc16d838821657bb19b54f19eabd2960fa3e54c0a2e3517bf`. All 54 Manhattan and 47 Queens area files matched their capture manifest. I inspected all 26 Manhattan and 22 Queens JPGs on sheets, with the 1910 archive and both 2026 archive variants reopened at original capture size. The viewer places the model left and De Leeuw print right. The full-page alternative retains the caption. The 1910 test date is a software sample, not the exposure day.

- **1910.** The bank stands left and the second tall frontage follows to the right. The adjacent dome and the projecting cornice in the print are missing from the model. The model shows the third, low frontage. It withholds the next three. The strict earlier-than-year filter omits 37 even though its field says 1910. It also omits the 1974 and 1920 records at 39 and 41. There is still a gray block visible on the right. To test the apparent match I cast a ray at canvas (700.5,475.5) through eligible building polygons. The nearest candidate is 20 East 17 Street, BIN 1016090, at optical depth about 151 m. The gray wall cannot safely stand for 41. I flagged this to the builder.
- **December 26, 2026.** With the split unchecked, the right-hand tower rises higher in the picture than the bank. Checked, the front drops below the bank and a taller rear volume peeks out behind it. The plate does show a lower projected right cornice than the left. That broad visual ordering cannot verify a period roof, and the low modern building at 39 still differs conspicuously. The comparison image remains fixed while the study changes.
- **Independent render measurement.** I projected the 41 frontage endpoints at 60.45 and 42.6 m using the sidewalk pose above. For horizontal canvas coordinate 700.5 the two projected top edges lie at y≈25.8 and 174.7. In the uncompressed 960 × 640 canvas pair, column 700 changes from rows 26 to 174. Across the pair 20,529 pixels differ by more than ten in the largest absolute RGB channel, spanning x588–804 and y23–579 inclusive. This includes shading changes. To reproduce, take the unit forward vector from eye to aim, unit right from forward crossed with +Z, and up from right crossed with forward. Divide each point's camera right and up projections by forward depth, multiply by 480 / tan(27.5°), then add horizontal and subtract vertical from (480,320). Interpolate along each projected roof edge. The numerical agreement tests the change in the displayed model only.
- **Other views.** The bank at 20 East is withheld in the 1951 test and present in the 1956 test. Both show a 1951 aerial locator. In Queens the 1924 southeast selection is withheld while the 1927 mass is visible with the 1924 aerial still explicitly labeled. The northeast comparison retains a separate building. The blocked camera controls produce near-flat walls in the Manhattan and northeast Queens tests. They are failure demonstrations, unsuitable for assessing a frontage. No street photograph establishes the Astoria entrances.

The source and numeric replay commands above passed byte-for-byte. The independent screen review is AI-assisted, using Chromium captures. Physical-device, community, human and historical sign-off remain open.

### Wording revision C

I checked compact SHA-256 `e27561574d04b41b667620dc943b2735906d71660b64347734f12c068d62ef40`. All 28 Union Square PNGs, including the print and each archived camera comparison, were byte-identical to B. The revised 1910 capture explicitly names the three withheld records at 37, 39 and 41 and explains why a more distant block shows through. I inspected both 2026 control panels again. The lower roof is still optional and visibly restricted to a modern comparison. The wording addresses the main interpretive risk I raised. It does not resolve the identities of the earlier buildings.

All 47 Queens files and the nine east-bank JPGs remained byte-identical from B to C. Only 17 Manhattan JPGs changed, all for the bank at 31.
