# Four-area inventory, dated building changes and fixed plan views

**R1 remains open. Zero of six rounds and zero of 48 required R1 camera families accepted.** This fifth investigation follows [R1D](R1D_EXECUTION.md) at 69ebea1. The new records are useful for finding missing work. They do not establish continuous histories or authorize publication.

## Where to look

* In **ChronoNYC-R1E.html**, choose an area and select **Compare at a fixed scale**. Set a width and switch between 1924 and 1951. The same target and horizontal ground width persist across dates. Dragging, zooming or switching camera modes releases that preset.
* Choose **Modern records** in **Compare with** to inspect one record omitted from the main layer. This opens on the 2024 mosaic. Another photo year is a deliberate comparison with modern data. Search by BIN, address or ID. Orange shows only the selected inventory geometry. Mixed-date coverage and historically filtered shapes remain separate layers.
* **Inspection.html** has 86 comparison pairs across two layouts. Use **Date corrections** to compare earlier and corrected filters. The image year stays separate from the record year. The camera register below each view carries the full 48 assignments, tests and stop conditions.
* **Inventory.html** covers all 698 permitted additional records. It begins with geometry only. Choose **All types** before searching metadata-only cases. Cards pair projected 2024 imagery with reduced app canvas captures. **Review.html** and **Pairs.html** contain the general gallery, 80 earlier research follow-ups and the focused source comparisons.

## Accounting

| Area | Original IDs | Ordinary comparison, including separate site | Modern geometry | Metadata only | Rights hold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Charlotte Street | 597 | 183 | 38 | 376 | 0 |
| Eastern Parkway | 197 | 96 | 85 | 16 | 0 |
| Union Square | 467 | 313 | 142 | 0 | 12 |
| Astoria | 840 | 799 | 41 | 0 | 0 |
| **Total** | **2,101** | **1,391** | **306** | **392** | **12** |

The count spans dossiers, dated features, line segments and polygon parts. A single property can generate several rows. Brooklyn counts 95 primary records plus one separate disputed site. No one should interpret the denominator as 2,101 buildings. The [pilot ledger](R1E_PILOTS.md) and [atlas ledger](R1E_ATLAS.md) explain the joins and exclusions. The private app contains no entrance payload from the review-only source. The metadata-only rows cannot generate replacement walls.

The 306 modern geometries consist of 123 pilot outlines, 117 street axes, two management polygons, four program lines and 60 structures with unresolved subtypes. Geometry stops at the source extent. Polygon boundaries are clipped as lines so the crop cannot add a new closing wall. Program lines can overlap and administrative street names can disagree with the apparent facade. No new curb, entry point, grade, track or 3D mass was inferred.

## Four decisions from the evidence

1. **Charlotte Street**. The first excluded record at rank 181, 1679 Southern Boulevard, fits the window. It can appear as a modern outline. On Boston Road, predecessor structures, a 2005 demolition sign-off and new-building permits make 2005 ambiguous for two current shapes on lot 51. The dark roof in 2001–02 and the brighter horseshoe form by 2006 support that caution. Neither imagery nor a permit establishes an exact occupancy date.
2. **Eastern Parkway**. An 8th Avenue address caused the original filter to miss the Montauk Club. The designation, alternate Plaza Street addresses and historic atlas support investigation, with no claim about door position. At 856 Washington Avenue, the administrative year 1928 proved unsafe for the current shape. A 2016 demolition, later new-building records, temporary certificates and a roof change support withholding it through 2019.
3. **Union Square**. The main park polygon and the southern vertex used for the 170 m camera belong to different parts of M089. The modern division cannot date the grade or the park edge. Earlier and current records at BIN 1085790 overlap. Withhold both from 2000–03. The 2007 LPC and 2008 DOB door actions for the Savings Bank identify work and leave the precise location unresolved.
4. **Astoria**. BIN 4008493 spans a demolition signed off in 2003 and a new building signed off in 2004. Retain the former candidate where supported by its interval. Keep the current outline out through 2004. Hold additional conflicts at BINs 4009963, 4008520 and 4008474/5. The 31st Avenue program line cannot establish the position of barriers. The 2014 and 2016 applications identify door work without locating an opening.

[TimelineHolds.ts](../../viewer/src/scene/TimelineHolds.ts) constrains the private comparison only. The unchanged pilot assets, database and ordinary pilot viewer cannot inherit an approval from this experiment. The additional NYC Maps inspection composites used to check roof changes stay in the private research cache. Their [provenance and links](../../research/r1/fifth/pilots/aerials.json) accompany the findings.

## What was measured

* The first uncorrected timeline produced 58 disagreements against the new expectations across 136 dated selections. The corrected build produced zero. Twenty-four prior and 24 revised screenshots document 12 selected records, including a positive control. Across the atlas, the four strongest current/former collisions no longer produce two active footprints during the disputed years. Seven small overlaps remain.
* Nine plan presets use local, north-up cameras and ellipsoid distances along the horizontal axis. The 34 dated plan captures cover parts of V-BX-01, V-BK-01, V-BK-02, V-MN-01 and V-QN-01. Another 28 captures exercise inventory examples and withheld shapes. The full set ran three times. Independent projection of the final 62 images had minimum grayscale correlation 0.99810. The largest 24-pixel offset score was 0.89235. All sampled visible line pixels in the tested band were within three backing pixels of the orange stroke. These checks assess the display. The same image projected two ways cannot validate its alignment on the ground.
* All 698 permitted additional records were selected in each of two layouts. The 392 metadata-only cases drew one image with no extra shape. All 612 canvas comparisons of 306 geometries passed with at least 0.99080 correlation away from the expected line. The score uses the half-resolution WebGL readback, before thumbnail encoding. Every sampled expected line pixel was within two reduced pixels of the stroke. These are automated comparisons with spot inspection, not historical acceptance of the entire inventory.
* The 104 general views passed 40 original-plane checks with minimum correlation 0.96062. Thirty-eight focused study captures retained the image, record, variant and disputed-geometry checks. Together with the 62 new views and 24 corrected time samples, the four main suites produced 228 final app captures. The [mobile file](R1E_MOBILE.md) covers seven flows and 83 captures. All seven passed after two rounds of UI corrections. Keyboard focus and record starts clear the sticky strip. Deliberate manual scrolling can still put a line beneath the strip. Long records require scrolling.
* The full build passed 17 delivery flows and the compact viewer passed 18, including wrong images, unavailable models, bad scenes, retry and stale responses. No unexpected console or page errors. Each build intentionally produced five HTTP failure diagnostics. Four separate cold entries required 7,574,518 uncompressed response bytes in the compact viewer. Its 45 files total 35,194,721 bytes. The full default tree remains over the 45 MiB budget at 69,166,231 bytes. The standalone HTML embeds data and does not provide the compact server's transfer savings.
* A second build from the authorized local caches reproduced the complete full tree, compact tree and portable HTML byte for byte. The extracted compact ZIP served on loopback at both sizes with no external requests. All 22 research artifacts, five schemas, 11 findings, 279 policy tiles, five protected zero-window checks and 159 tests passed. One third-party pytest deprecation warning remains. Release assets and protected paths stayed unchanged. No GPU, vault, real-device, sign-off or permission claim.

## Decision register

| ID | Domain | Defect | Change | Safeguard | Check | Result | Reopen when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | Inventory | Missing rows invisible | Reconcile IDs to dispositions | Restricted names and geometry excluded | 2,101 rows | Totals close | New source revision |
| E02 | Camera | Screen-dependent area | Explicit ground widths | No control fitting | Negative shifts and flips | 62 projections passed | Viewport or CRS change |
| E03 | History | Current geometry shown too early | Suppress bounded contradictions | No model backfill | 136 date selections | 58 failures reduced to zero | New plans or permits |
| E04 | Access | Focus hidden and years split | Measure sticky region and wrap whole buttons | Test enlarged text | Seven workflows | 7/7 passed | New text or panel size |
| E05 | Delivery | Regressions from deferred loads | Exercise failure and recovery paths | No fallback geometry | 35 flows | All passed | Any change to build graph |
| E06 | Interpretation | Projection score mistaken for truth | Keep source labels and flags | No approval control | 48 family register | 0 accepted | Independent evidence and review |

## Next R1 priorities

1. Freeze held-out curb and ground controls before fitting any alternative transformation. Separate flight strips and scan damage. Complete native-resolution overlapping tiles, full camera metadata, grade references and blind checks for the five partially exercised families. Plan each remaining camera independently.
2. Resolve the seven small intersections and ambiguous shared lots against deeds, before/after photographs and signed plans. Extend dated checks beyond the selected transition years. Keep doors, wall planes and community history separate from permit dates.
3. Challenge the 306 context records visually against independent references, in both directions, and add independent human review. Audit metadata-only records for missing neighboring image windows. Test at actual device zoom, landscape, interrupted network and graphics context loss. Recover release budget without invalidating comparison fidelity.
4. Keep private community review preparation, the DORIS firewall, Red model exclusions, Sanborn rollover, anti-defamation rules and zero-window policy in effect. No outreach, public deployment or Drive upload. Repeat R1 until all [program gates](PROGRAM.md) are evidenced.

[Build and replay](R1E_REPLAY.md)
