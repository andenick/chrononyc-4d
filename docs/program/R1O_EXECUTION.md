# R1O · Reading the four areas without WebGL

**0/6 accepted. Public release held.** In the private [replay](R1O_REPLAY.md) select **Open lightweight 2D map** or add `reader=1` to the comparison URL. With WebGL 2 disabled the comparison starts here automatically. Choose a year, use **Find** and switch **Outlines** off and on. Change the record date to test the same place against a different year. The original 3D studies remain available on compatible devices.

The image, the date used to filter records and the date of a published map can all differ. A gold outline marks a candidate. An empty result can mean that the date or evidence is inconclusive. Nothing in this exercise establishes vacancy, use, construction completion, a door location or a change of address.

## Four ways a comparison can mislead

| Site | Inspection and correction | Still open |
|---|---|---|
| Charlotte Street | The first school detail cut off the track. Moving the camera 23 m south and widening the framing shows the yard. The 1947 printed park overlaps the school outline. We added a warning and kept coordinates unchanged. | The [crossings](R1O_PILOTS.md) show discrepancies of roughly 44–52 m. Test dated surveys independently. Minford and 1565 holds persist. |
| Eastern Parkway | The USGS cross is a map symbol. Pale lines at repeated raster boundaries cross the [museum site](R1O_PILOTS.md). The 1924 scan damage is separate. The library stays withheld at the sheet’s 1940 photo date. | Confirm the Arch bases with independent ground ties and a new shadow observation. Recover the museum stairs and plaza by phase before modeling them. |
| Union Square | A [1907 photograph](R1O_ATLAS.md) shows four columns and five tall side openings. Open **Bank photograph** to compare it with the corner. LPC documents completion of the building. We removed an unsupported opening claim. | The photograph cannot locate the rear wall. A separate lot appears in 1912. The combined shape remains withheld through 1955. |
| Astoria | A [second survey](R1O_ATLAS.md) supports a deep opening at 30-86 32nd Street. Both its center and the polygon centroid reject taps. The adjacent roof selects BIN 4008510. | No historical courtyard date or grade. Keep 33-02 31st Avenue hidden in 1924. Registration moves its modern outline into the apparent road. |

## What was rendered

[Planned controls](../../research/r1/fifteenth/reader/design.json) preceded the first build at 855b2fe. [Corrections](../../research/r1/fifteenth/reader/decision.json) preceded the second at 15999c2. The [first](../../research/r1/fifteenth/reader/first.json) and [corrected](../../research/r1/fifteenth/reader/captures.json) sets each contain 100 captures. Five sites including the detached Brooklyn control, five image years, fit and detail, image and overlay. The detached site has a current-only outline and its small window can yield identical frames. It is excluded from Eastern Parkway counts.

- Each clean image was reviewed beside an independent resampling of the same verified source window and the built overlay. At 811 × 625 CSS pixels and DPR 1 the second build covers 21,309,290 interior samples over 50 clean frames. The largest per-frame mean absolute channel difference was 0.77 on a 0–255 scale after Gaussian smoothing at radius 2. The comparison tolerates resampling differences and shares the source crop and area extent. It cannot validate georeferencing.
- Exactly ten canvas PNG hashes changed, all school details. A third run reproduced all 100 corrected PNG hashes and verified identical canvas RGBA hashes across three successive animation frames per view. Four supplemental whole-page JPEGs varied between those runs. The canvas results do not guarantee deterministic browser chrome. The independent pilot and atlas reviewers checked five vintages, selections, masks, date holds and negative controls. The 1947 sheet uses July 1 of 1941 for Central Park and 1940 for Brooklyn as comparison dates. The precise exposure dates remain unknown.
- A valid 2024 Bronx image substituted for Manhattan produced an empty map and a working retry. A different photograph likewise failed verification. Tested keyboard input, pinch followed by immediate tap, search, year switching, navigation and [five layouts](../../research/r1/fifteenth/reader/checks.json). The automated screen checks cover horizontal document overflow and visible control bounds at normal text size. Direct file navigation was denied by managed Chromium. Standalone HTML ran in isolation over loopback.
- All eight original pilot checks stayed under 250 draws. Bronx 66/66/138/165, Brooklyn 187/101/125/223. Both 3D and minimap landmark picks passed, with LP-00821 locked. Default requests excluded the optional 2K tier. An explicit switch loaded 49 textures and returned to 1K. Also checked 27 emulated phone views of the prior construction comparisons across three builds. Zero console or page errors in completed browser checks.
- Baseline 244 tests. Final 266 passed with a dependency deprecation warning. Both runs passed strict research 22/22, Wave 6 5/5 and 11/11, policy 279/279, five zero-window protections, zero violations. Public and immutable assets unchanged.

## Delivery measurements

Chromium 156.0.8078.79 on Linux, WebGL disabled, 390 × 844 touch emulation. Five fresh browser contexts per area with 20 Mbit/s download and 80 ms latency via CDP. [Timings](../../research/r1/fifteenth/reader/perf.json) start at navigation and include two animation frames after finding the ready map. A station tap confirms selection. Repeat navigation in each context can still transfer the entire response. Transfer sizes are browser estimates. The last column measures 30 repeated taps inside one 2024 target per area from pointer release to a second animation frame.

| Area | Cold median ms | Repeat median ms | Max cold bytes | Repeat selection p95 ms |
|---|---:|---:|---:|---:|
| Charlotte | 1135 | 1072 | 1,262,941 | 50 |
| Eastern Parkway | 1632 | 1539 | 1,657,970 | 58 |
| Union Square | 1096 | 1041 | 1,292,242 | 50 |
| Astoria | 1114 | 1039 | 1,240,113 | 47 |

[Independent delivery audit](R1O_STORAGE.md) restored 514 HTTP bodies. Compact fits at 46,967,843 original bytes with 218,077 to spare. Full default uses 80,944,110. Even the compressed full archive exceeds 45 MiB by 19,226,836 bytes. The optional desktop pack is separate. A clean rebuild reproduced both default inventories, standalone HTML and both archive pins. The loopback transport provides local integrity checks only. It cannot certify portal authorization.

## Next experiments inside R1

1. Separate pilot and historical study delivery by explicit task. Test a bounded working set with immutable releases, stale revisions, cancelled downloads, revalidation, memory pressure and five area loops. Report the combined overrun until it is genuinely resolved. Keep raw sources and comparison quality intact.
2. Tie the schoolyard, Arch, bank and courtyard to independent dates and observations with the original shot IDs. Recover track locations and service dates for both pilots. Continue the [previous work](R1N_EXECUTION.md) on disputed building dates. Review full-resolution failures individually before changing geometry.
3. Repeat all required 3D, lighting, object-ID and depth passes on the resulting candidate. The current 2D checks add supporting evidence only. Full historical searches, 48 camera families, physical devices, owner access, GPU and vault work, accessibility, human and community review remain open. [Disposition](../../research/r1/fifteenth/reader/disposition.json) records zero accepted rounds. No outreach or Drive upload. Pages and R2 stay held.
