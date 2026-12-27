# R1AG · Can a reviewer trace the scene to the page?

**R1 investigation 33. No rounds accepted.** [Private comparison and replay](R1AG_REPLAY.md) · [Design pinned at d8b1883](../../research/r1/thirtythird/design.json) · [Measurements](../../research/r1/thirtythird/scores.csv).

A search for **1510** now leads to the lot description, its address limits, the precise scan and the next check. Use **Read the source notes** on any of four new plates for just the observations tied to that page. Choose a question ID to reopen the broader record. The register works independently of the image and simulation dates. Bookmarks use IDs such as `#BX/E06/T03`.

## Four decisions

| Area | New reference in the viewer | Question coverage | What remains unsafe to infer |
|---|---|---|---|
| [Charlotte Street](R1AG_PILOTS.md) | 1919 conveyance, 1533–5 Charlotte to 1510 Boston. Four corner dimensions and five stories with stores. | 47/120, 84 notes | The residual tract cannot be assigned to 1500 by arithmetic. No transfer of this footprint or façade. |
| [Eastern Parkway](R1AG_PILOTS.md) | 1867 reservoir plate 51. Underhill and the Flatbush diagonal lead to a gate house. | 57/120, 80 notes | The entrance differs from the plaza shelters. No measured alignment, Arch shadow correction or railway date follows. |
| [Union Square](R1AG_MANHATTAN.md) | A. Wittemann, published 1895. Mounted Washington, fence and curved traces. | 83/120, 134 notes | Exposure time and both statue transfers remain unknown. A separate sightline test for the west island reverses under plausible changes in viewpoint. |
| [33rd St at 31st Ave](R1AG_QUEENS.md) | 1920 First Ward paving table. Fourth Avenue, Broadway to Jamaica, sheet asphalt. | 53/120, 106 notes | Paving supports a material along the segment. No curb placement or 1924 address inferred. Reject the unstable affine fit, including its 615.79 m extrapolation failure. |

All 37 new observations carry an exact question, statement, source location, locator and SHA-256. The earlier 367 use report references. Twelve questions received a first reference. Of 480 open questions, 240 still have none. A locator can point to a conflict or a failed identification. No historical asset was promoted. Three research agents divided the primary work into the pilots, Manhattan and Queens. They then independently cross-checked the other areas' screens or the numerical study.

## Why ordinary winter views can match a different year

The unchanged private R1AF 3D pilot provided the native frames. The four-area comparison is a separate offline app using those captures, twenty pinned plan frames, twelve reference cards and a search index. Manhattan and Queens still have plan views only. Every snow switch below was applied by browser instrumentation. No material or terrain file was changed.

First reproduce all 150 R1AF decisions, including 11 failures. Then cross terrain snow, snow on upward model faces and snow on remaining model faces in all eight combinations. Apply the same diffuse and roughness operations as the ordinary draw on enabled surfaces. Split the model groups at normalized interpolated normal Y ≥ 0.70. Keep unknown surfaces. Test the whole projected region and a terrain tag separately. The reserve changes both image and viewpoint. Dates change sunlight as well as snow. Isolate a surface only within a row.

| Brooklyn scene at noon, 2026 | Samples | Whole ordinary vs 1951 | Ground tag ordinary | Interior only | Failed / 20 |
|---|---:|---:|---:|---:|---:|
| Feb 1, 152 mm, 1996 aerial | 62,666 | −.07747 vs .09161 | .05708 | .05708 | 12 |
| Feb 14, 51 mm, 1996 aerial | 62,666 | .07663 vs .12913 | .72032 | .72432 | 3 |
| Feb 14, 51 mm, rotated 2024 aerial | 64,798 | .05793 vs .07017 | .64831 | .65231 | 3 |

These are Central Park USW00094728 depths without a synthesized flag. Terrain masking visibly washes out the crosswalks and pavement in the first scene. Upward model snow brightens the library and Arch. At 152 mm, either terrain alone or upward faces alone can reverse the full ranking. At 51 mm each alone preserves it, but the combination loses at both poses. Other model faces add less than .001 average gray value. A white roof in a model establishes no local snow history.

All 18 failures favor 1951. Four come from repeated baselines. The eight conditions account for **14 failures in 48** and all six isolated source checks pass. Pearson tests compare against a vertical flip, four 20-unit shifts on the 1024-wide reference grid and the other three years. More than 100 samples, at least 25% retention and a strict lead are required. These are correlated diagnostics, never independent observations of historical truth.

[Full correlations and contrasts](../../research/r1/thirtythird/scores.json) preserve all 540 correlations. A separate reviewer reproduced them and all 36 on/off contrasts. Seams matter. Changing upward snow alone moved a nominal ground sample by 44.09 gray levels. A **post hoc** sensitivity check requires the nearest tag and its eight neighbors to agree on terrain. The maximum fell to zero in all three cases. Deep-snow ground still loses .05708 to .29790 on 36,536 retained samples. The other interior counts are 36,536 and 32,784. These extra rows leave every planned decision intact.

At 0.70 the absolute geometric slope test counted 201, 201 and 258 samples above threshold that failed the signed normal test. The derivative includes undersides, some projected samples share a pixel, and eight-bit encoding limits precision. Do not relabel those surfaces as damaged roofs.


## Inspection, correction and rerender

1. The first rotated capture failed. The app reported idle while orbit damping continued. Model draws changed from 406 to 275. Keep the 26-frame rejected run in `QA/drift`. The repeat waited at least 260 frames for 20 consecutive unchanged view matrices on the ground layer, then restored the models. All 24 non-rotated PNGs matched the first run. The final 36 frames have fixed within-group camera and inventory, including exact baseline repeats. The two dates share identical 1996 aerial PNGs. The four earlier Brooklyn controls also match byte for byte across builds.
2. The review app originally mixed aircraft and simulation dates, asserted rail identification from curved lines, and clipped the paving table in zoom. Reviewers checked the scans against 24 draft frames. Separate dates, conservative wording and a new zoom center preserved the Bronx corner and the Queens ditto marks at 320 pixels. The complete Queens price is visible at 1280. Small screens require panning. We also removed the 1897-specific streetcar prompt from unrelated Union Square plans and changed the Bronx heading to the intersection.
3. A second build added a strict-interior readout and explicit grid units. The reviewers rechecked the 24 corrected screens. A question could still show unrelated observations under a page search. The final filter isolates exact receipts. Tests check two Brooklyn, three Bronx, two Manhattan and one Queens observation, with matching digests at both widths. The separate all-question view retains conflicting records.
4. Final Chromium review used loopback, then offline operation at 1280, 320 and 390 CSS pixels. Direct local file navigation was blocked by the managed browser. We tested keyboard navigation, hash reload on 1510, search recovery, zoom, scroll, slider and scope. All 37 displayed locator tuples matched the source registers at both tested widths. No console errors, page errors or horizontal overflow. The 161 comparison screens matched the preceding build byte for byte. Another 30 screens exercise navigation, source notes and score tables.
5. [Display audit](../../research/r1/thirtythird/display.csv) matched 483 underlying image digests. On 113 non-dialog views it sampled two halves and one thumbnail against the source files using browser bounds, excluding the slider and edges. Minimum smoothed brightness correlations were .99791 left, .99595 right and .94547 thumbnail. These are display checks. Dialogs need separate visual review. We inspected contact sheets, zoomed pages, native snow and tag outputs and matched the new plates to the source entries. Neither the 339 comparisons nor the contact sheets establish historical fidelity.
6. [Verification](../../research/r1/thirtythird/verification.json) includes reports and counts. Baseline 349 tests, final 359 with one pytest deprecation warning. Research 22/22, Wave 6 5/5 and 11/11, Policy 279 tiles and five protected structures with zero violations. Active tile budget 14.68 MB and total 19.01 MB. The unchanged default private pilot tree remains 82,412,297 bytes and exceeds the delivery budget. No release build or historical geometry change. The 62,398,077-byte field tool is for private inspection.

[Next investigation](../../research/r1/thirtythird/replan.json) stays in R1. The 44 disputed records, 48 camera families, broader source coverage, independent historical controls, real hardware and community review remain open. No hamtaro or cold-vault access. No immutable edits, public deployment, pushes, Drive transfers or outreach.
