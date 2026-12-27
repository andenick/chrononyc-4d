# R1AB • A building missing from the screen

**R1 stays open. Zero of six rounds accepted.** This is investigation 28, starting at `d81b913`. Read the [frozen controls](../../research/r1/twentyeighth/design.json), [replay instructions](R1AB_REPLAY.md) and [next investigation](../../research/r1/twentyeighth/replan.json). The four-area app, private pilot mode and comparison book serve different purposes. The compact viewer is unchanged. Only the two detailed pilot scenes gained the delivery checks.

## What failed in the actual app

We kept the initial Charlotte Street camera at 1160 × 760, October 1977 and the 1951 OTI layer. We intercepted only BIN 2010278, the curved building labeled 1500 Boston Road. The R1AA viewer reported idle when the server returned 503 or a truncated file. It accepted a different valid school mesh at the same URL with zero errors. That left walls on the bend. A healthy draw count or a quiet console would miss this error.

The private build checks both staged index files and 279 GLBs by length and SHA-256 before parsing. The source recipe cache cannot certify the staged bytes. The private trees differ from `viewer/public` and require the pinned assets. The checks establish agreement with the reviewed package. They cannot authenticate a replaced application, prove the accuracy of a model or establish rights. The old truncation reached the parser. B rejects it earlier. We have no independent parser fault after successful verification.

| Reproduction | Observed result |
| --- | --- |
| Old 503 or truncation | School still present, curved building gone, false idle |
| Old wrong GLB | Wrong walls attached under the expected ID, false idle |
| B 503, 18-byte file, other GLB, equal-length one-byte corruption | Each retained one unavailable ID after 35 requests. 34 loaded and seven submitted, idle refused. Each missing crop matched the old 503 |
| Recovered B, clean B, post-eviction, return from aerial inspection, repaired index | Eight submitted, matching camera and zero maximum RGB difference in the tested region |
| Leave the site, retry and return | One attached in the zoomed view. Queued until return. Only one replacement fetch, then eight submitted |
| Switch while pending | Bronx remained busy. Brooklyn ended with 50 requested, 41 drawn and no carryover or errors |
| Corrupt root index | Distinct index alert. No model requests until the verified index loaded |

The [machine comparison](../../research/r1/twentyeighth/recovery.json) uses a fixed 169 × 185 px rectangle about the faulty building, [482,651) by [380,565). This is a diagnostic region selected after inspection. Loss changed 19,271 pixels against the clean run. All failures and console messages were retained. Nine expected console errors in the repeated leaf challenge, one on the bad index and three in the separate offscreen 503 run. No page errors. The clean run and cancellation control had zero console errors. A completed network queue is not proof of historical coverage. Cache growth when resizing is expected.

## Review and revision

A exposed failure, retry, refresh and counts. Independent code review found that a second retry could abort the first. B tracks cache entries eligible for eviction separately from unresolved IDs. A retry can wait until its building is in view. Disposal invalidates cached depth and shadows. Three keyboard activations during a delayed response caused one replacement request, confirmed by the request log. An unending pending request remains a residual.

At 320 × 568 the first correction still hid the school. Independent review estimated 79% of the canvas was under text. B moves the full warning, community context and weather into the controls, reducing obstruction to roughly 14%. The phone recovery showed 16 submitted buildings, restored focus to the active area and preserved the mixed-date warning. Switching back to desktop left 61 loaded, 16 eligible, eight attached and eight drawn. The tallies count unique IDs. Requested is cumulative in the current area, loaded is resident, eligible applies the chronology and holds, attached checks scene membership, drawn counts main camera submissions including merged geometry. None measures pixel visibility through occlusion. In inspection mode attached stayed eight while drawn fell to zero.

The first switch harness checked too soon and stopped before the request arrived. The replacement waits for the actual route. The Node date harness initially failed to load Vite's ESM mode constant in CommonJS. The corrected fixture supplies the review mode, retains all date and selection assertions and checks retry eviction. The cloud browser blocked direct local file navigation. We loaded the same HTML bytes into a blank Chromium document. All 27 figures decoded without outside requests, errors or horizontal overflow at widths 320, 390 and 1280. This is browser emulation.

## Historical checks

- [Charlotte and Eastern Parkway](R1AB_PILOTS.md). The bend is clearer in 1996 and 2024. A 1951 dark arc cannot verify a 1977 roof or floor count. The recess and lot 1 versus 17 conflict remain. The old block test rejects the 1565 proxies. The Mount Prospect survey predates the plaza and remains unregistered. Aerial shadows may explain a mark. Canopy or structure can produce elevated returns. Neither establishes the pavilion footing.
- [Union Square](R1AB_MANHATTAN.md). The Washington and Lincoln plates distinguish the figures. The wider plan includes both candidate positions for Washington. The 1924 mark remains unidentified. No precise relocation date or second independent Home portal exposure emerged.
- [Astoria](R1AB_QUEENS.md). The corner diagram, four dated views and two neighbors constrain the search. The sign offsets have different reference lines. Keep the selection out of 1924 and keep the entrance unplaced.

The [winter replay](../../research/r1/twentyeighth/winter.csv) reproduced R1AA byte for byte. Both normal and returned 2026 winter views lose to controls for both 1996 and 2024. Isolated aerial scores 0.94242 and 0.95687 win. This tests image correspondence only. No model approval follows. The 1940 and 1977 views still show the same broad forms despite different dates. The Brooklyn overview shows abrupt terrain edges and sparse coverage. The rail and Arch shadow residuals remain open.

## Gate ledger

The stored register now has 230 observations across 161 of 480 questions. All 480 remain open, as do the 48 camera families. There are still 44 chronology holds. No surveyed placement, historical verification, real-device result, bulk vault or GPU run, community review or public authorization is inferred. All eight standard B views passed with 66, 66, 135, 162 and 183, 101, 121, 222 calls. LP-00821 and LP-01963 passed both pick paths. The optional local tier loaded 49 textures only on demand and returned to 1K. Zero console or page errors on the standard path. Compact remains identical at 47,172,923 bytes, with 12,997 bytes to spare. The full default pilot tree is 81,194,672 bytes and remains over 45 MiB. Policy accounting covers a different subset.

Local branch only. Pages and R2 remain held. No Drive uploads, outreach or change to the license, attribution, zero-window or immutable-file rules.

Baseline research 22/22, Wave 6 5/5 and 11/11, Policy 279/279 with five protected locks and 326 tests passed. Final verification retained these gates with 329 tests passing and one dependency deprecation warning.
