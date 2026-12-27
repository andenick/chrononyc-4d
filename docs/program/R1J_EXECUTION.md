# R1J · Inspect the same record on the map and in 3D

**R1 remains open. Zero of six rounds accepted.** In the private viewer, select **Compare map & 3D**. Choose one of eight subjects or select a shape directly. The fixed grid-north plan and the movable 3D camera share a selection. **Recenter** brings the site back into view. A click on empty ground clears the selection. The outline of the Memorial Arch spans an opening that a 3D ray can pass through.

Use the upper year strip to change the reference. Use the date below the plan to change the records. Check both dates before interpreting a scene. **Image only** strips the plan overlay and disables picking on that image. A pink band indicates a scan gap. A missing record, a gap, or a withheld model cannot establish vacancy. The Union Square engravings open on demand.

[Replay and archive guide](R1J_REPLAY.md) · [Charlotte Street and Eastern Parkway](R1J_PILOTS.md) · [Union Square and Astoria](R1J_ATLAS.md) · [Independent tests](R1J_INDEPENDENT.md) · [Pre-build commitments](../../research/r1/tenth/link/design.json)

## What the comparisons support

| Study | Observed in the built app and sources | Decision and next control |
|---|---|---|
| Charlotte Street | The 1924 and 1951 crops contain long roof rows. Spaced houses and yards appear in 1996 and 2024. The 1912 numbering stops short of 1565 on the tested range. Three older proxies lie over 100 m away. Two laser surveys give 5.48 m at the 90th percentile on the modern footprint, close to the 5.46 m reference. | Keep the proxies separate. The present BIN 2010282 stays hidden through 1985. The deeds do not date occupancy. Seek a renumbering order, a legal lot change sequence, a site-specific 1977 frame and an occupancy record. |
| Eastern Parkway | The 1924 shadow extends north of the Arch. Applying later local grades leaves 2.567 and 2.303 m errors against a 1 m warning limit. Both tests reuse the same image marks. Four high clusters span over 84 m against a 36 m schematic group. A negative control also has a high return. | Keep the group withheld. No shadow-based translation. Hide the Arch through 20 Oct 1892 and show a dedication study from 21 Oct. Use 31 Dec for year-end bronze studies in 1898, 1900 and 1901. Seek independent bases, a flight index, ground section and dated views of each phase. |
| Union Square | The 1860 and 1863 Homer wood engravings show a rider and fence. Pale pavement at the modern anchor in 1924 gives no old position. A compact feature is visible in a circular enclosure in 1996 and 2024. Six held-out mid-band survey samples fit in the pedestal footprint. Their median height differs from the study top by 0.2574 m. | Show only two boxes totaling 3.9624 m for Parks 1676 at the 26 Dec 2026 snapshot. The 28° axis has no assigned facing. The gold disk marks a different record. Locate dated plans of the earlier island and the 1931–36 works before attempting the previous setting. |
| 33rd Street at 31st Avenue | The grid and road crossings read clearly in the later imagery. The 1947 map symbol and text occupy much of the crop. A 1927 listing for 31-05 33d predates the southwest inventory year. Two northwest structures share lot 4006160072. | Keep all five IDs distinct. The southeast shape enters in 1925 and southwest in 1929 under a conservative annual rule. Test predecessors, entrances and frontage against permits and dated photographs. No door or tenancy assignment. |

The [atlas report](R1J_ATLAS.md) gives accession numbers, usage decisions, survey design and address conflicts. The [pilot report](R1J_PILOTS.md) gives plate numbers, negative controls, counts and uncertainty. Only the two CC0 Cleveland Museum of Art illustrations were added to the scene sources. The previously cropped and reprojected NYC OTI mosaics and USGS sheets retain their original private-review limits.

## Inspect, correct and rerender

1. The R1H baseline kept a stale selection on 8 of 8 empty clicks. An annual filter also admitted the Arch before dedication and a modern monument before the inventory snapshot. Corrected selection and eligibility in the integrated viewer. A first full-tree check rejected the raw bounds for `bldg_bx_b2966_2010279`. Restored the previously audited R1H private tile inputs and reran the audit. Public tiles stayed unchanged.
2. The first linked build missed three scan bands crossing the plan because no corner fell inside it. Changed the warning to use painted coverage. Record damage outside the crop still warrants a separate warning. Revised the cameras and added the two checked engravings. A subsequent phone review found the toolbar and date strip could cover part of the comparison. Separated the controls from the image and brought the plan and date control into view together.
3. Independent review on `bab725ae` passed 48 desktop and 48 emulated touch probes, including misses, holes and withdrawn geometry. The ordinary view passed 14 hits and eight misses. Reject a missing Arch study instead of substituting a later phase. Corrupt mesh, reference and engraving injections produced visible errors and recovered on retry.
4. Changed “1 models” to “1 model” and repeated the capture matrix on `7f977573`. A strict comparison flagged eight changes. Inspection found four Brooklyn count labels and four previous-date focus highlights. The [comparison checker](../../scripts/r1j_review.py) now constrains both regions by filename, location and bounds. All 102 plan PNGs matched byte for byte, all scene traces matched and 116 of 124 JPEGs matched. An independent eight-state follow-up checked the wording build. The earlier 96 spatial probes remain attributed to their original build.

## Coverage and limits

| Final compact build | Records | Whole screens | Plan buffers | Forward and reverse date steps |
|---|---:|---:|---:|---:|
| Charlotte Street | 183 | 28 | 24 | 12 |
| Eastern Parkway | 95 | 32 | 28 | 16 |
| Union Square | 313 | 32 | 26 | 14 |
| Astoria | 799 | 32 | 24 | 12 |

The four main scenes contain 1,390 records. A separate disputed Brooklyn record stays isolated. Review included the final contact sheets, all 20 source comparisons, date sequences, phone states, and 15 additional fault, full and portable screenshots. The source sheets show an independent resample of each stored crop, the browser image, eightfold RGB error and the modern overlay. The maps use 720 × 480 pixels and a fixed local window. Across 1924, 1947, 1951, 1996 and 2024 the best correlation was at zero offset for all 20. Minimum correlation was 0.999979. Maximum among 80 controls shifted 20 pixels was 0.960558. This measures transfer from existing crops. A wrong geographic transform applied upstream could pass every check. The USGS map is too coarse to place doors or sculptures.

[Transfer](../../research/r1/tenth/link/transfer.json) · [Rerender](../../research/r1/tenth/link/delta.json) · [Recovery](../../research/r1/tenth/link/recovery.json). Chromium software WebGL reported zero page or console errors. Synthetic context losses and deliberate integrity warnings are recorded. Layout probes used 1360 × 850, 390 × 844, 320 × 660 and 844 × 390. Watch the lower plaque marker near the controls on short landscape screens. Physical devices, large text and assistive technology remain unverified.

Strict research passed 22/22, Wave 6 passed 5/5 schemas and 11/11 findings, and Policy v2.0 passed 279 tiles with zero violations and all five zero-window protections. Pytest rose from 211 to 219 passing tests. The remaining warning is a dependency deprecation in AnyIO. TypeScript and Vite passed. The private compact build is 37,188,095 bytes in 47 files. Its four first-load body estimates are below 2 MB each. The combined viewer still exceeds budget at 71,167,103 default bytes. The optional 2K tree is excluded from delivery.

## Next R1 work

Reserve unused ground features on separate source originals before fitting each historic layer. Keep check points outside the fit, publish per-feature residuals privately and reject unstable or ambiguous joins. Rebuild only supported phases, then repeat the locked camera list with reference, overlay, occlusion and uncertainty views. Reopen mismatches for independent review. Continue the archive queue, including the Boston Road and Eastern Parkway rail dates. Complete real-device, GPU, cold-vault, community and human gates separately. Source discovery, object histories, all-family visual review and registration remain incomplete. Cloudflare Pages and R2 remain held. No Drive uploads or outreach.
