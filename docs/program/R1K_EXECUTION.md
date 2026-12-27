# R1K · Can the same ground features be identified across a century?

**R1 is open. Zero of six rounds accepted.** The four areas now have a private **Inspect aerial alignment** view. It pairs the 1924, 1951 or 1996 mosaic with 2024 at the same scale and position. In 174 comparisons of 58 candidate landmarks, the researchers recorded 127 possible matches and withheld 47. None qualifies as a surveyed ground control. We applied no translation or warp.

[Bronx and Brooklyn readings](R1K_PILOTS.md) · [Manhattan and Queens readings](R1K_ATLAS.md) · [Independent image and camera tests](R1K_INDEPENDENT.md) · [Replay and archive guide](R1K_REPLAY.md)

## Findings that affect reconstruction

Each table cell gives **readable pairs / attempts**, then the root mean square separation and nearest-rank 95th percentile in metres, measured in the viewer grid relative to 2024. Missing readings do not enter the distance calculations. Every group has fewer than 20 observations, so its 95th percentile is also the maximum.

| Area | 1924 | 1951 | 1996 |
|---|---|---|---|
| Charlotte Street | 8/15 · 6.38 / 9.68 | 12/15 · 6.01 / 12.78 | 13/15 · 5.07 / 8.43 |
| Eastern Parkway | 6/15 · 7.87 / 12.00 | 14/15 · 7.74 / 15.32 | 15/15 · 5.30 / 9.85 |
| Union Square | 11/18 · 4.94 / 8.54 | 5/18 · 3.94 / 5.63 | 18/18 · 2.45 / 4.76 |
| Astoria | 6/10 · 9.14 / 16.09 | 9/10 · 5.90 / 7.58 | 10/10 · 2.20 / 3.42 |

- **Charlotte Street.** Even the 1996 pairs exceed the context warning limits. The western arm at BX09 falls in a modern shadow. BX04 differs by 12.78 m in 1951. Require independent path plans and an earlier road survey before assigning these offsets to any building or lot.
- **Eastern Parkway.** BK02 differs by 15.32 m in 1951. BK12 may compare a walkway or a building gap to a street in 1924. BK04 is the only manual candidate that survived the separate 1996 image test. A basin and its surroundings can retain similar contrast through substantial change. This cannot resolve the Arch shadow.
- **Union Square.** Only five of 18 junctions supplied a reading in 1951. The relatively low distances reflect a restricted sample. MN18 was withheld after reinspection for a possible elevated obstruction. Keep the old Washington island, park grade and changed path alignments open.
- **Astoria.** QN08 at 36th Street and 31st Avenue reads 15.21 m east and 5.25 m south in 1924. It is a neighboring crossing. All nine 1951 readings point north, averaging 5.53 m north. The different directions across dates preclude a single adjustment. Preserve the identities at 33rd Street separately.

[Pre-registered comparison](../../research/r1/eleventh/ground/design.json) · [All offsets, missing values, means, medians and quadrant counts](../../research/r1/eleventh/ground/report.json). Columns and rows are continuous from the outer northwest image corner. Convert each axis independently with the scene extent, reversing the sign of image rows for north. Orange shows a possible older reading. The mint circle anchors 2024. Each reading radius is an estimate. The grid does not settle the datum, ground survey or historic street layout. Dark borders mark cropped coverage. All mosaics are previously seen OTI derivatives within the same source family.

The [ground gate](VISUAL_REVIEW.md) requires at least 12 independent stable fit points plus eight additional blind checks, distributed across the footprint and separate faces. No site has this evidence. The initial context warnings of 4 m RMSE and 7 m p95 help triage the readings. Passing a numerical threshold on this sample carries no acceptance credit. All parcel, elevation, street-face and historic appearance claims still need independent evidence.

## What the other tests measured

| Question | Evidence and decision |
|---|---|
| Can a second method distinguish reliable points? | A frozen gradient matcher recovered 254/254 whole-pixel controls. All 127 fractional peaks fell within one pixel. One failed a separate support check. No displaced negative passed. Only four of 100 lattice probes and zero of 27 curb probes passed on actual imagery. Roof edges and shadows undermine the four apparent matches. The separate, non-blind trial retained one of 54 evaluable manual pairs. |
| Did the app sample the intended image window? | All [232 browser canvases](../../research/r1/eleventh/ground/transfer.json) passed an independent resampling comparison. The highest mean absolute channel error was 0.9963 on a 0–255 scale. All 928 shifted comparisons had greater error on the common support. This checks transfer from the stored sources only. |
| Could buildings hide the chosen point? | The initial camera blocked 16 of 58 center rays. A quarter of the horizontal offset cleared the centers but still obstructed two neighboring rays at MN10. At the final offset of (84, −188, 890) m, all 58 centers and 464 one-metre neighbors were clear in the tested snapshot. Different dates and manual orbit positions can produce different occlusion. |
| Could an earlier overlay survive a failed interaction? | An extended run showed stale rings despite Hide marks after 45 views. This recurred on the intermediate build. Resetting the backing buffers before each new request and using readback-friendly contexts cleared all ink in the rerun. The camera caption also persisted through eight of eight pans. All eight cleared after the fix. Corrupt old and modern inputs now blank both images, block the jump and recover on retry. [Fault receipts](../../research/r1/eleventh/ground/recovery.json) |

## Visual review and remaining limits

The final compact index begins `aecdd0cd`. The team reviewed all 174 historical screens, four zoomed views, four hidden overlays, four 3D transitions and four returns to the linked plan. The raw inventory also includes 232 unique PNG buffers, with each 2024 buffer checked for repeatability on the three historical passes. Sixteen independent browser jumps and four phone area switches passed. Full and standalone builds produced matching images across four sizes. No console or page errors were recorded in the final sweeps. Short landscape screens need vertical scrolling. Some mobile menu labels truncate when closed. Hiding marks removes the scale bars while the crop width stays visible. The overview enlarges arrows eightfold for legibility, so a long arrow can extend into the margin. Use the paired panels for measurement.

The 60-page private fieldbook groups the actual captured image layers by location. It reproduces the circles from the measured vectors, credits the NYC Office of Technology and Innovation and preserves unresolved cases. Every page was rendered for inspection. See the PNGs for lossless pixels. The evidence archive includes the failed runs' logs and the final build checks. TypeScript and Vite passed. The compact app contains 47 files and 37,234,846 bytes. The combined default tree exceeds budget at 71,211,837 bytes before optional 2K assets. The compact archive is private. It does not authorize deployment.

Strict checks passed for 22 research artifacts, five schemas, 11 findings and 279 policy tiles, including the five zero-window protections. The baseline had 219 passing tests and the final suite had 226. AnyIO emitted a pytest deprecation warning. Public Cloudflare Pages and R2 remain held. No Drive uploads, outreach or historical sign-off.

## Next R1 cycle

1. Seek separate source families. Prioritize original flight rolls, control surveys and rectification metadata for each date. Preserve original borders, fiducials, acquisition times, ground resolution, units and license decisions. Reserve untouched blocks before identifying points. If unavailable, record the failure and keep the layer uncorrected.
2. Test the specific outliers using dated park construction drawings in the Bronx, plaza and curb surveys in Brooklyn, elevated-line and grade records in Manhattan, and the eastern Queens sheet boundaries. Recover the corresponding model and map histories. Do not use these 58 points as sealed controls.
3. Pair an independently dated street view with each hero. Preserve missing cases and test foreground depth, floor count, doors and roofline against the built app at fixed poses. Continue the unresolved Boston Road and Eastern Parkway track histories, Arch shadow, early island and former Charlotte address work. Keep the full 48-family shot list open.
4. Repeat the blind, device, performance, rights, cold-vault, GPU, ethics and community gates. A cloud software renderer cannot validate physical hardware or grant human acceptance.
