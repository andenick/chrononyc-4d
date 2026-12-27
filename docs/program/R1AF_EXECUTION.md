# R1AF · What covers the aerial?

**Investigation 32 within R1. Zero of six rounds accepted.** [Open the private comparison or replay the study](R1AF_REPLAY.md). The [frozen design](../../research/r1/thirtysecond/design.json) at `a33bad6` follows `0a3f174`. All six incoming file hashes and the prior study's 108 rows matched, including all 46 failures. The new app, analysis and checks are at `5e6bacd`.

## Where the image disappears

The library roof, the long block at the left of the frame and the ledges on the Arch remain visible against the pale February ground. When we remove ground snow in the test browser, the road becomes legible, but the upward-facing parts of the models stay bright. The full scene still scores higher against 1951 than against the selected 1996 aerial. This explains why testing only the clearest ground produced a misleading impression of agreement.

The new **Keep aerial under models** option lets reviewers separate those effects. With the divider on, both sides use the same native imagery. The right retains the simulated buildings, lighting and weather on models. Terrain effects and illustrated rails are suppressed. The option clears during an image change and on closing the comparison. The normal winter rendering and the original failures are preserved.

| Fixed camera and image | Full samples | Ground in both seasons | February ordinary | October ordinary | February ground snow off | February aerial with models | Aerial alone, either date |
|---|---:|---:|---:|---:|---:|---:|---:|
| Eastern Parkway 1996 | 62,666 | 37,198 | −.07747 | .22827 | .11614 | .19790 | .94278 |
| Charlotte Street 1996 | 53,345 | 45,831 | .07610 | .52542 | .36394 | .62885 | .95268 |
| Charlotte Street 2024 reserve | 46,729 | 39,876 | .07677 | .55306 | .39056 | .61768 | .96425 |

Each pair uses noon on February 1 and October 5, 2026. Central Park reports 152 mm depth for February. The October terrain snow uniform is zero. We have no block-specific snow measurement and no measured cloud cover in these daily fields. The aerial acquisition times remain unknown. Source-only projected samples were identical across each pair. The test uses unmodified source images and lossless WebGL buffers. The earlier study used browser JPEGs and different combinations of camera, time and imagery. Do not subtract the two failure counts to estimate improvement.

### A test independent of brightness masking

In a temporary test shader, the visible terrain fragment writes green. The historical building material writes red where its normalized world normal has y ≥ .70 and blue elsewhere. The render retains native geometry, depth tests and discard. Only colors within eight levels per channel qualify. Unmatched and mixed pixels stay in the full result. This test shares the camera, geometry and registration with the app. It checks visibility independently of the earlier brightness threshold. It cannot independently establish historical geometry.

* In the Brooklyn winter frame, 37,101 of the 37,198 tagged ground samples also passed the black–white visibility test. The tag pass identified 5,072 upward-facing samples, 18,273 other building samples and 2,123 unclassified. The red category includes ledges, so it cannot serve as a roof inventory.
* For the snow-off experiment we standardized the full scene and each candidate over all 62,666 samples. Summing each class's share of the difference in correlation with 1996 versus 1951 gives +.09226 for ground, −.09415 upward, −.00634 other building surfaces and −.00503 unclassified. The upward terms alone outweigh the positive ground contribution. This is an additive accounting of the score, not proof of a wrong building or a snow-depth error.
* On the same ground in February and October, the selected source scores .05708 and .91707 respectively in the ordinary Brooklyn view. Disabling ground snow lifts February to .91061. The whole-frame February control still loses .11614 to .12939. The optional aerial underlay gives .19790 versus .09386. The observational reference has not changed.
* The reserve camera moved closer by one wheel step of −139 at (371,411). A separate reviewer reproduced its 50 rows and checked all 54 image hashes. February passes narrowly at .07677 versus .05795 for the flip. A low score that wins against weaker alternatives is insufficient for approval.

[150 results](../../research/r1/thirtysecond/scores.csv) cover six scenes, five renders including the repeat, and five populations. **139 passed and 11 failed.** All failures are in Brooklyn in February. The scene and its repeat failed all five populations, and ground snow off failed the whole test. [Per-alternative correlations and surface contributions](../../research/r1/thirtysecond/scores.json) are retained. The alternate years, vertical flip, four offsets and correlated samples are controls, not independent historical observations.

## Four-area inspection

The private field review combines 20 unchanged plan views, 30 measured pilot views and eight reference plates or diagrams. The new register exposes all 480 questions, with independent period, topic and evidence filters. Thirty-eight new observations raised the number with at least one reference from 212 to 228. There are 367 observations and 252 questions with no recorded reference. All questions stay open.

| Area | Observations and referenced questions | Evidence compared and remaining limit |
|---|---:|---|
| [Charlotte Street](R1AF_PILOTS.md) | 79 · 47/120 | The printed southwest corner lease names 1510. The March 26, 1921 entry reads 1510 despite OCR reading 1610. A different March 19 entry concerns 1500. The separate Wilkins description concerns 1506. The bend on the 1924 plan does not resolve the lot histories. Keep the current footprint withheld for that date. |
| [Eastern Parkway](R1AF_PILOTS.md) | 75 · 54/120 | The 1896 account locates track changes and a fifteen-foot landing at the north end of the plaza. It does not place tracks along Eastern Parkway. Grade, curvature and print distortion remain alternatives in the column test. Keep the assembly withheld and the shadow residual open. |
| [Union Square](R1AF_MANHATTAN.md) | 118 · 78/120 | The west-side plate captioned 1897 shows a figure behind a patterned enclosure, a streetcar and the park opposite. Compare the two 1894 views. The figure likely depicts Lincoln. Neither plate supplies a transfer date. The conditional viaduct proposal is not evidence of construction. |
| [Astoria](R1AF_QUEENS.md) | 95 · 49/120 | Excluding the test intersections from estimation reduces the 1924 discrepancy at 31st Avenue from 13.4 to 4.3 m with local weighting, but increases 1996 from 1.4 to 3.3 m. Allow roughly 6 m reading uncertainty. The neighboring block 616 descriptions cannot date block 623. Preserve the original alignment and 33-02 hold. |

Manhattan and Queens retain plan comparisons only. No new GLB, date, permanent correction to imagery or promotion of a disputed site follows. The 2,101 inventory records, 44 disputed records and 48 open camera families carry forward.

## Revisions and independent checks

1. A displayed pre-filter totals as if they described filtered rows. The Manhattan cue also assumed the streetcar plate. In the narrow view, the Queens zoom cut off years. B recomputed counts, clarified the plan captions, adjusted text zoom and framed the 31st Avenue chart. Full pages and the Broadway panel may require panning or Fit.
2. In A and B the short 1916 excerpt inherited a 44 px minimum button height. That altered the vertical crop on phones. C separates the crop from the touch target. A reviewer confirmed the visible 1510 and block 2966. We now check rendered contrast inside all 78 non-dialog thumbnails. The minimum grayscale standard deviation was 27.955. The 320 px Bronx excerpt measured 42.505. These checks catch blank images, not transcription mistakes.
3. The three desktop and mobile runs each saved 110 screenshots. The final reviewer confirmed hashes, registry counts, plan captions and zoom. Chromium loaded over loopback, then ran offline at 1280, 320 and 390 CSS pixels. No horizontal overflow, page errors or console errors. The 320 × 640 DPR 1 and 390 × 844 DPR 2 live comparisons also passed. The 1924 left image stayed grayscale across both color settings. Model color can change on the right.
4. The two desktop checks compared normal splits, underlays and returns to the earlier build. All measured pixels were within eight levels on both sides. Each side covered 148,771 pixels per desktop check, excluding the seam and margins. This excludes DOM overlays. The 85% aerial click left the inspector untouched. The scene side selected both protected landmarks and confirmed the Arch lock. The delayed 1924 texture did not displace 2024. Changing pilot cleared both controls.
5. Baseline 343 and final 349 pytest checks passed with one deprecation warning. Research 22/22, Wave 6 5/5 plus 11/11, policy 279/279 with five protected and zero violations. TypeScript and Vite passed. Eight pilot views recorded 66/66/135/162 Bronx and 183/101/121/222 Brooklyn calls. 3D and minimap picks and the local 49-texture lazy 2K cycle passed without console or page errors.

[Verification](../../research/r1/thirtysecond/verification.json) includes capture hashes and coverage. Compact remains 47,176,421 bytes. The 82,412,297-byte private default pilot tree exceeds the release budget. No protected files changed. No push, release, Drive upload or outreach. Physical devices, local winter ground truth, independent historical control, remaining source and camera coverage, vault and GPU work and human and community approval remain open. [Next investigation](../../research/r1/thirtysecond/replan.json).
