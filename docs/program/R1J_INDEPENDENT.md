# R1J independent checks of the four linked plans

**Private software review.** Chromium 156.0.8078.79 with software WebGL, HTTP loopback, unmodified compact bytes. The five final runs used index SHA-256 `bab725ae04faefe2559dcda3690e0c963091e64a21ecf68964d149c7b28cf803`. All five reported zero page or console errors. No historical registration or release was approved. The checks measure behavior at selected controls. They do not complete a reconstruction round.

The [test plan](../../research/r1/tenth/independent/plan.json) precedes the browser runs. The [ordinary R1H baseline](../../research/r1/tenth/independent/baseline.json) used index `a0123e7f`. The [first linked build](../../research/r1/tenth/independent/gap-before.json) used `ac0df025`. An intermediate build `456a5635` fixed the scan warning. Only the final receipts below count toward the final results.

## Findings and corrective decisions

| ID | Area | Failure or challenge | Evidence | Mechanism | Decision | Final retest | Remaining limit |
|---|---|---|---|---|---|---|---|
| J01 | Four areas | An empty click left the previous record selected | 8/8 R1H margin clicks retained a visible ID after 14/14 positive picks | The old miss path left selection intact | Clear the ID, picker and highlight on misses | 14/14 positive, 8/8 blank in ordinary mode | Deliberate drag gestures excluded |
| J02 | Brooklyn | Composite shown before dedication | R1H showed the 29.6 m composite on 1 Jan 1892 despite a later-bronze warning | Annual start and mixed-phase asset | Withhold until dedication, then use phase studies | 1 Jan withheld, 21 Oct 1892 study has 23.6 m rendered span, transitional dates checked | Dedication does not date every element |
| J03 | Manhattan | A modern point appeared on 1 Jan 2026 | R1H point visible almost a year before its inventory date | Year-granular membership | Show only at the snapshot | 25 and 27 Dec withheld, 26 Dec admitted | No older location or orientation confirmed |
| J04 | Bronx, Manhattan | Pink warning missing when damage crossed the plan | All 3 positive controls failed in the first linked build | Every band vertex lay outside the viewport | Use painted mask coverage | 3/3 positive warnings restored, Brooklyn negative control passed | Thin subpixel slivers untested |
| J05 | Brooklyn | Initial QA expected every damaged record to have visible pink | 448.266 m² of one record intersects damage outside the centered plan | A record extent can exceed the viewport | Score record and map independently | Record warns, map has no pink, nearest damage 7.670 m away | Pan or use full coverage to inspect the damage |
| J06 | Queens | Two IDs on one lot could collapse into one | 4430932 and 4430931 both use 4006160072 | A lot identifies neither structure uniquely | Require exact record identity | Both footprints and both surfaces selected separately on both devices | No doorway or tenancy inference |
| J07 | Phone | Lower part of SE Queens mass reached the floating toolbar in the intermediate build | Visual review at 390 × 844 | Floating controls occupied render area | Separate layout rows | Four areas clear of toolbar and photo strip | Physical device and larger text untested here |
| J08 | Phone | First QA run rejected a projection change on date switch | A wrapped withheld caption changed canvas height | The oracle assumed a fixed projection across different layouts | Hold target, rotation and position fixed, reproject the same world point | All 8 withdrawn points missed on mobile | An unchanged screenshot coordinate is required only on desktop |
| J09 | Bronx | Earlier and live identities risk conflation | Separate held ranch and live BIN 2010282 | Street label alone cannot link the sites | Exercise the proxy with the hold explicitly opened, then test live BIN separately | Leap-day gap and later start retained | The date of occupation is unknown |

## What was independently measured

[Desktop](../../research/r1/tenth/independent/desktop.json) at 1440 × 900 and [touch emulation](../../research/r1/tenth/independent/mobile.json) at 390 × 844, DPR 2, each passed **48/48 spatial probes**. Each run included 40 snapshot clicks and 8 additional clicks at withdrawn dates. The 40 comprise 16 direct plan and surface hits on eight identities, 16 intervening misses, four initial clears and four adversarial geometry checks. Each positive starts from a different selection or no selection. Each click checks the browser hit target before sending a pointer event. The selected value, canvas ID, locator ID and inclusion state must agree. The 8 extra clicks use the same world points in both views for the first excluded date in each area. A stale triangle index or plan path could fail this test even with the right label.

| Site | Locator width | Active shapes intersecting home plan | CPU triangles in snapshot model | Snapshot + withdrawn clicks per viewport | Desktop date states |
|---|---:|---:|---:|---:|---:|
| Charlotte | 108 m | 18 | 5,484 | 5 + 2 | 5 |
| Eastern Parkway | 100 m | 1 | 12,621 | 7 + 2 | 11 |
| Union Square | 56 m | 2 | 10,048 | 7 + 2 | 6 |
| 33rd St and 31st Ave | 156 m | 60 | 22,088 | 21 + 2 | 8 |

The home plan matched the polygon intersections without extra bounding-box candidates. The CPU triangle counts describe the independent model. [Geometry code](../../research/r1/tenth/independent/geometry.py) reads the supplied local coordinates, reconstructs prisms with holes, and decodes the study GLBs after digest verification. It converts east/up/negative north to east/north/up and adds the render offset of 0.08 m. It projects through the reported orthographic camera, checks target centering and inverse consistency to a normalized tolerance of 0.000001, and finds the nearest two-sided triangle using Möller–Trumbore. A screen hit is independently predicted from the geometry without reading the renderer's face-to-record table. Camera metadata and scene coordinates still come from this application. These checks cannot establish absolute geographic accuracy.

The four extra geometry checks are paired counterexamples. The center of the Arch is inside the footprint. A 3D ray through its passage at 5 m clears the mesh. Washington's center selects the plinth. A plan click 2.45 m to the side misses the rectangular base while falling inside the old 3 m point disk. The test assumes a 28° grid axis and two blocks of 5.1816 × 2.9718 × 0.254 m and 4.572 × 2.3622 × 3.7084 m. These are study assumptions. There is no modeled figure.

### Date interpretation

The desktop run checked **30 date states** with the 2024 photo fixed. Mobile repeated the first excluded date and the 26 Dec 2026 snapshot for each site, eight states in total. The [ordinary replay](../../research/r1/tenth/independent/ordinary.json) also preserves 15 date observations for comparison with the earlier UI.

- Charlotte's disputed ranch, explicitly enabled only in the ordinary diagnostic, remained absent through 29 Feb 1984 and appeared on 1 Mar. Live BIN 2010282 was absent through 31 Dec 1985 and admitted on 1 Jan 1986. The separate proxy coordinates and deeds do not establish continuous occupancy or clearance.
- The Arch was absent on 20 Oct 1892 and admitted on 21 Oct. The 1898, 1900 and 1901 studies use 31 Dec as an inspection convention. The probe checks withholding earlier in each transition year and retention of the 1898 study on 1 Jan 1899. The snapshot uses the 1901 study.
- Washington was absent on 1 Jan 1931, 31 Dec 1936, 1 Jan 2026 and the days bracketing the snapshot. Its earlier placement remains unresolved.
- Queens visibility strings in the receipts use the order SE 4008898, NE 4009053, SW 4008438, NW 4430932 and same-lot 4430931. The SE record remains withheld through 1924, then appears in 1925. The SW record appears in 1929. An annual threshold is a display rule. It cannot resolve historical address numbering.

### Scan damage and navigation

The [gap checks](../../research/r1/tenth/independent/gaps.json) independently recomputed the affected sets from the supplied polygons. Counts were BX 6, BK 1 and MN 54 in 1924, plus MN 21 in 1951. Queens has no supplied mask. None of the four home plans touched a mask. Test probes therefore recentered on affected records. The 1924 Bronx and Manhattan intersections measured 423.494 and 758.139 m² of the displayed plans, and 1951 Manhattan measured 227.437 m². Brooklyn's large affected record extended beyond the visible frame. Image-only mode removed plan IDs and restored them on return. Moving to 2024 cleared damage notices without changing the selected record. The 1947 map edition kept the chosen record date until Match year set 1 July 1941 for Bronx and Queens or 1 July 1940 for Brooklyn and Manhattan. A missing mask does not certify an undamaged photograph.

[Phone navigation](../../research/r1/tenth/independent/navigate.json) retained linked mode on three consecutive area links and reset to the new anchor in each destination. Switching to outlines removed the linked parameter in all four areas. Reopening restored the same camera. In the snapshot state the 3D canvas occupied y 33.59–283.59 CSS pixels, the toolbar 285.59–335.59, the photo controls 404.58–456.58 and the plan 537.97–775.97. The linked tests separately zoomed, recentered and closed and reopened each panel.

Contact sheets covered all 47 final captures, with 12 desktop, 12 phone, four navigation, four damaged-record and 15 ordinary frames. Highlights and withheld states were visually consistent in these samples. The camera can still hide a selected feature behind another mass. The site note describes the anchor even if another record is selected. Screenshots remain private. The receipts retain frame hashes for local comparison. No other browser engines, physical phones, public deployments, or new source imagery were used.

## Replay

Run from the repository root with assertions enabled, Chromium, Playwright, NumPy, SciPy and Shapely supporting constrained Delaunay triangulation. The first check only needs Python and the stored receipts. A new run requires the private compact build with its review and tile folders. Use a fresh directory outside the repository. The harness rejects requests beyond its loopback server and uses no application patches.

```bash
d=research/r1/tenth/independent
p=.venv/bin/python
app=/workspace/scratch/r1j/final
out=/workspace/scratch/r1j-independent/replay
$p "$d/check.py"
$p "$d/baseline.py" "$app" "$out/ordinary"
$p "$d/paired.py" "$app" "$out/desktop"
$p "$d/paired.py" "$app" "$out/mobile" --mobile
$p "$d/gaps.py" "$app" "$out/gaps"
$p "$d/navigate.py" "$app" "$out/navigation"
cp "$out/ordinary/baseline.json" "$out/ordinary.json"
cp "$out/desktop/paired.json" "$out/desktop.json"
cp "$out/mobile/paired.json" "$out/mobile.json"
cp "$out/gaps/gaps.json" "$out/gaps.json"
cp "$out/navigation/navigate.json" "$out/navigate.json"
$p "$d/check.py" "$out"
```

The checker compares the five new receipts with the two saved adverse cases. It rejects mixed HTML or per-area scene digests. Replay the adverse runs separately with the earlier R1H pack and the first R1J compact build. Browser rasterization and focus timing can affect frame hashes across machines.

## Follow-up on the count wording

A [separate desktop smoke run](../../research/r1/tenth/independent/wording.json) checked the subsequent private package with HTML SHA-256 `7f977573accf803195dff4b96f34ac3d79db64bd73718c939ec67ada85a6af7c`. All four scene digests matched the preceding suite. All eight dates passed, four frames were inspected and no console or page errors occurred. Brooklyn changed from “0 models in scene” on 20 Oct 1892 to “1 model in scene” and “1892 study” on 21 Oct. The other tests straddled 1 Jan 1986 for Charlotte, 26 Dec 2026 for Washington and 1 Jan 1925 for SE Astoria. All four returned the proper anchor ID and transitioned from withheld to included. This follow-up covers singular and plural visible counts. Missing-model wording was checked in source only. The mobile and full spatial receipts above belong to `bab725ae`.

```bash
$p "$d/wording.py" /workspace/scratch/r1j/release/pack "$out/wording"
```
