# R1T • Which entrance aligns with the camera?

**The school axes aim near the right part of the north wall. Neither massing model contains the observed entry.** The library portal comparison still exposes buildings through the gap beneath the approach. Retain both failures. No historical geometry, access or release approval.

## Which door?

The [Board of Elections poll-site register](https://data.cityofnewyork.us/d/mifw-tguq) adds an administrative control. Its rows were updated October 29, 2018. Querying BINs then street addresses returns the same two records. Searching by name also caught a Central Library on Merrick Boulevard in Queens. Reject it.

* Site 10090, BIN 2009865, identifies 1550 Crotona Park East for voters. A separate field places an accessible entrance on the side near Suburban Place. The two municipal axes for Suburban Place in [R1F](../../research/r1/sixth/pilots/axes.json) pass about 83 m from the east wall midpoint and 142 m from the west. This favors the east side for wayfinding. The school diagram places two accessible arrows on the yard elevation. An approach around the side could reach one, but the gate and path are unknown. The site's geocode lands 8.65 m west of center and 3.06 m behind the inner wall. Reject point-to-door snapping. Retain the [DOE classification caveat](R1R_PILOTS.md).
* Site 11630, BIN 3029665, gives 10 Grand Army Plaza for both entrances and no coordinates. [LP-1963 pp. 6–7](https://s-media.nyc.gov/agencies/lpc/lp/1963.pdf) describes broad shallow stairs, four central stages, and a secondary ground-level entrance beside the stairs rising to Mount Prospect Park. A shared address cannot establish a step-free central approach. The record postdates the 2005 plaza filing and predates its 2023 signoff. The [aerial sequence](R1H_PILOTS.md) shows intervening changes.
* The [school survey directory](https://survey.nycsca.org/bcas/) and [mechanical inspection 3400](https://survey.nycsca.org/bcas/enc_rpts/X061_M.pdf) further match X061 and 1550 Crotona Park East on February 25, 2026. This record supplies no entrance measurement. Archive searches q0–q8 did not recover a cleared opening-era exterior. Boston City Record volumes do not document the Bronx. The two Githens catalog records were checked as metadata only. One is restricted and the other has no affirmative image clearance.

## Independent projection challenge

I froze the [geometry and minimum counts](../../research/r1/twentieth/pilots/freeze.json) before measuring this slice or inspecting new frames. The same surveys supported earlier roof and ground work. This wall test has known context and no independent temporal holdout.

I re-inspected [X061](https://survey.nycsca.org/bcas/enc_rpts/X061_A.pdf) pp. 2 and 13. In the [R1P crop](R1P_PILOTS.md), north is down. The thin rectangle under the recessed central line may describe an entrance projection, canopy, or schematic roof edge. The main arrow is about 0.45 m west of nominal center. Inner north wall vertices 25 and 29 span 42.678 m. Their midpoint **(59.296, 87.863)** lies 0.11 m along-axis from the projected outer chord midpoint. Scaling the 63 × 12 pixel rectangle by inner or outer width gives 8.07 × 1.54 or 7.96 × 1.52 m. Each source pixel corresponds to about 0.13 m under these assumptions. No certified scale.

In the R1R entrance crop, the visible opening spans 42% of the central brick bay. The lamp pair spans 66%. Opening and bay centers differ by 1.1% of bay width. The pointed transom apex height above threshold is about 1.85 times apparent door height. Perspective, snow, open leaf, material depth and manual picks affect all ratios. The lights, pale surround, lettering and blue doors date to the modern view only. Full door replacement is recorded in 2008.

Test class 1 and 6 first returns, excluding withheld samples, within ±3 m of the inner north line. Use the R1R 29.05 m NAVD88 base, and central ±3 m versus the 6–16 m portions west and east. Positive values project outward. Require five samples in each portion and a middle median over 0.8 m beyond both sides in **both** low bands. The [full result](../../research/r1/twentieth/pilots/entrance.json) retains spread and 2 m bins.

| Packet | Height over base m | West n | Middle n | East n | Median offsets W / middle / E m | Decision | Limitation |
|---|---|---:|---:|---:|---|---|---|
| 9306 | (2,8] | 94 | 31 | 34 | 0.56 / 2.33 / 0.94 | Excess +1.77 / +1.39 | Lowest center 4.86 m |
| 4920 | (2,8] | 18 | 4 | 24 | 0.49 / 1.87 / 0.81 | **Fails minimum** | Lowest center 5.51 m |
| 9306 | (8,16] | 132 | 126 | 207 | 1.99 / 1.13 / 1.63 | Opposite sign | Canopy possible |
| 4920 | (8,16] | 9 | 31 | 24 | 1.58 / 0.53 / 1.56 | Opposite sign | Sparse west |
| 9306 | (16,22] | 27 | 6 | 44 | 2.47 / 0.14 / 1.97 | Opposite sign | Possible roof interception |
| 4920 | (16,22] | 4 | 2 | 4 | −0.33 / −0.19 / −0.07 | Fails minimum | Too sparse |

The low-band height check is exploratory. 25 of the 31 later central returns lie between 4 and 6 m high. Neither packet resolves a low door plane. Two [2015 trees](https://data.cityofnewyork.us/d/uvpi-gqnh), 375401 and 375402, stand roughly 6.4–6.7 m outward near the flanking controls. The census cannot identify returns or crown widths. Separate wall below 4 m, projecting cornice and vegetation in a future authorized ground survey. Do not extrapolate a vertical face down from these points.

## Shared grid and eye comparison

I inspected the five pilot stations in each candidate at 720 × 480 in both proxy and study passes. Compared each north-up grid diagram, aiming axis, and frame ID/depth buffers against R1S B. In the grid views the dark observer dot with a white ring marks the eye, the small white dot the aim. These views use the 2017 eye in 2024 surroundings. Keep bxFront as an access negative within the children's area, bxWalk as an observation hypothesis outside it, and bxCorner as an incomplete overlap case.

**School wall check.** Project a point 3 m above model zero at the measured plan center to sample a location on the suspected bay. Read camera-space forward depth at the containing pixel. This tests the proxy's wall position, not a particular door height. The study has no blue door, inscription, glazed transom, lights or fence at this location. At the oblique station a different wall may occupy the same pixel.

| Station | Pixel x, y | Plane m | Proxy m | Study m |
|---|---|---:|---:|---:|
| bxWalk | 351.3, 286.0 | 20.189 | 20.187 | 29.028 |
| bxFront | 356.2, 342.1 | 56.824 | 56.823 | 65.393 |
| bxCorner | 155.4, 361.0 | 53.434 | 53.400 | 65.112 |

**Spot challenge.** Repeated the [R1S](R1S_PILOTS.md) overlap test with identity axes and the same 79 Bronx and 68 Brooklyn published elevation spots. Zero marks fall inside any admitted pilot square. The closest distances to fitted squares in A / B / C are 0.715 / 1.772 / 0.715 m for Bronx mark 14300052013 and 6.032 / 8.032 / 6.032 m for Brooklyn mark 19300136128. Keep both as misses. No snapping to the nearest cell.

**Observed pixels.** A ec0483b1 draws squares outside the original survey crop. B 53f7d15a removes those edges, reducing BX/BK from 191/194 to 131/123 fitted squares. C 0ec637cd widens the source cut and supports 223/229. These numbers describe sampling, never an uninterrupted sidewalk. Table counts use the proxy except for pairs, which give proxy / study. Empty pixels lie vertically between ground hits in one column, so wider surfaces can expose more unsupported space. Other-building pixels lie below the target within its occupied columns.

| View | Ground px A | B | C | Empty px C | Other below C | Visible failure | Retain |
|---|---:|---:|---:|---:|---:|---|---|
| bxWalk | 27,091 | 21,142 | 28,229 | 3,145 | 0 | Blank wall separated from grid | Modern façade test |
| bxFront | 36,171 | 23,043 | 39,238 | 5,192 | 0 | Detached sliver at right | Access hold |
| bxCorner | 12,982 | 8,200 | 13,601 | 2,193 | 5,040 / 4,385 | Underside and distant buildings | Footprint exclusion |
| bkFront | 7,312 | 4,194 | 8,586 | 11,449 | 2,328 / 2,328 | Isolated bands beneath approach | Disputed step |
| bkWing | 29,448 | 18,891 | 32,017 | 1,112 | 0 | Dark line under horizontal base | Earlier eye unsupported |

* Bronx. B's large lower-left gap at bxWalk recedes in C. The pale plinth and wall framing do not change. The detached pale-green sliver at bxFront comes from the remote corner corridor (207 px in C). Counterintuitively, the drop at bxCorner from R1S's 5,258 / 4,431 is entirely accounted for by **other terrain** visible beyond the corner. A replaces 233 / 46 former building pixels with IDs from the disconnected north corridor, B replaces 188 / 46, C replaces 218 / 46. None proves contact under the building. The overhead C exclusions show 17 building contacts and one sparse square. The three projected wall depths above remain unchanged through all candidates.
* Brooklyn. The grille and supports remain centered only in the study, the proxy stays featureless, and neither resolves the pale strip beneath the stair base. B loses support near the observer. C restores width yet still shows wide-spread exclusions at the main approach, 11 in this area plus one sparse square. The 34-cell group closest to the portal eye contributes zero visible pixels. The study shows 8,480 ground pixels from the next group only. Retain the 43 m warning, [1.67 m landing disagreement](R1R_PILOTS.md) and separate 1941 public inspection date. A useful next check would trace four distinct slope breaks from a surveyed stair section and test the 43 m conflict against both survey periods without compressing the full approach into a single stair flight.

## Replay and rights

Run offline from the repository in project Python with Pillow, NumPy, laspy, lazrs, Shapely and pyproj.

```sh
python research/r1/twentieth/pilots/entrance.py /workspace/scratch
python research/r1/twentieth/pilots/marks.py /workspace/scratch
python research/r1/twentieth/pilots/views.py /workspace/scratch a b c
```

[29 successful source receipts](../../research/r1/twentieth/pilots/receipts.json) include UTC, resolved URLs, byte counts and SHA-256. Initial sandbox connection attempts yielded no documents. City data and publicly posted SCA/LPC reports are used for factual study only. No photos, respondent details or third-party page scans redistributed. The [R1I](../../research/r1/ninth/height/receipts.json) and [R1Q](../../research/r1/seventeenth/pilots/receipts.json) packet hashes cover OCM Partners [USGS Post Sandy NYC](https://www.fisheries.noaa.gov/inport/item/49891) and [NYC Topobathy](https://www.fisheries.noaa.gov/inport/item/64728) via NOAA Office for Coastal Management. Horizontal EPSG 6347 through WGS84 to scene extent, vertical EPSG 5703. First returns are for the separate façade challenge only. No changes to the ground training set. App aerials credited to NYC OTI, CC BY 4.0. No new exports, contact, deployment or review sign-off.
