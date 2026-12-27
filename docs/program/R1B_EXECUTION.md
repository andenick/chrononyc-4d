# R1 · Second investigation of the four areas

**0 of 6 rounds accepted. All 48 camera families remain open.** This record supersedes the [first R1 inspection](R1_EXECUTION.md) for the private comparison build. R1B refers to a work batch inside R1. The earlier baseline is preserved at `c45a733`. Neither count of sources nor success in browser testing can establish historical accuracy.

## Where the evidence changed the app

Open the private **Sites.html** and start at Bristow Street. Drag the divider, choose the 2022 image, then turn on the reference footprint. The 2018 long roof sits between play areas. The 2020 image shows exposed ground within its footprint. By 2022 the courts occupy that footprint. These are layer years. No precise demolition or completion day is assigned.

The city's current footprint dataset still returns two buildings on lot 2029650082, both with 1931 construction years. The disputed polygon, BIN 2117970, is associated with 1330 Bristow Street through PLUTO. DOB uses **840 Jennings Street** for job 201202867 on the same BIN and lot. The [filing and permit](../../research/r1/second/epochs/bristow.json) show the permit was filed February 25, issued March 5 and set to expire December 31, 2020. The two registers describe one job. A failed lookup using a nonexistent description field is preserved alongside the successful retry. The returned record did not supply a narrative scope. Treat the permit as authorization, with the aerials as a separate line of evidence. Keep this record out of ordinary display until the interval can be defended.

The same control offers 14 mosaics for each of the Arch, the north end of Union Square and the Astoria crossing. The [56 crops](../../research/r1/second/epochs/epochs.json) use 224 tile inputs at z18. The years include one **2001–02 composite**. We excluded the unconfirmed 2004 layer and deprecated 2022 service. See the [independent reading](R1B_EPOCHS_REVIEW.md). These are four small site histories. Only 1924, 1951, 1996, 2024 and the 1947 USGS map editions cover the entire comparison windows in the WebGL app.

### Other high-priority decisions

* **Bronx.** The October 5, 1977 itinerary records a possible stop at the Boston Road intersection. A camera at 1565 remains unproven. Two deeds recorded in December 1985 are distinct from the earlier agreement. A 2003 new-building permit for BIN 2088011 conflicts with the modeled 1988 start. Both 1425 Charlotte records share a lot. Avoid carrying the filing to the other building. See [Bronx and Brooklyn evidence](R1B_BX_BK.md).
* **Brooklyn.** Reservoir plan plate 51 confirms features and orientations. Independent surveyed control and the historic datum remain missing. Check the disputed landmark identifier against the official designation record. Avoid treating a change in the Arch shadow direction as a ground correction. The separately linked Empire Boulevard site, BIN 3029669, shows a current outline and both address observations. It has no inferred 3D mass or historic interval in that comparison.
* **Manhattan.** Contemporary press supports a public unveiling of Lafayette on September 6, 1876. The dispatches may share a parent. The April 23, 1932 bandstand program identifies a scheduled event. Neither fixes sculpture positions or grade. Searches now distinguish AddressPoint 1061103 at 31 Union Sq W from 1019636 at 31 Union Sq. See the [Manhattan and Queens investigation](R1B_MN_QN.md).
* **Queens.** On lot 4006160072, 30-94 33 St resolves to BIN 4430931. The neighboring 30-98 point uses BIN 4430932 and status 4, whose definition was not established. A street label cannot identify the active entrance. The [final Astoria inspection](R1B_FINAL_QN.md) also found overlapping former and current geometries. Retain source IDs, dates, polygons and parts. Never collapse by BIN alone.

All **32 P0** inquiries have a recorded result. The [80-row queue](../../research/r1/followup/queue.csv) remains the original assignment list. Inspect the follow-up text within the camera checks in **Review.html**. A partial or negative result does not close a case. The remaining 39 P1 and nine P2 assignments still require investigation alongside unresolved P0 items.

## Three private builds and what failed

In **ChronoNYC-R1B.html**, select an area, choose **Coverage and scan gaps**, then use **Next edge record** or **Next scan gap**. Coverage uses mixed dates and includes disputed candidates. Gold indicates old edge or off-image records, white indicates overlap with a marked band, pink indicates excluded image strips, cyan traces the prior image boundary and orange identifies the selection. Fit reserves space for controls. Use the normal date-filtered modes for hypotheses about a single date. The detailed Bronx and Brooklyn pilot modes use the original aerial windows and separate material layers.

| Window | Previously inside | Crossed boundary | Off image | Now inside | Smallest margin in local metres |
|---|---:|---:|---:|---:|---:|
| Charlotte Street | 164 | 5 | 14 | 183 | 16.658 |
| Eastern Parkway core | 76 | 3 | 16 | 95 | 16.653 |
| Separate Brooklyn case | 0 | 0 | 1 | 1 | 16.655 |
| Union Square | 249 | 64 | 0 | 313 | 11.771 |
| Astoria | 710 | 89 | 0 | 799 | 11.208 |
| Total | 1,199 | 161 | 31 | 1,391 | 11.208 |

The [source receipts](R1B_TILES.md) account for 936 distinct OTI tiles, 672 newly fetched and 264 rechecked. The Brooklyn request was partitioned with a shared column. The original projected Astoria envelope extended about seven pixels beyond the southern support edge. The inscribed UTM grid now leaves room for interpolation. The Bronx and Brooklyn retain the pilot transform. The decoded WebP layers match the sampled RGB arrays exactly. Geometry inside a rectangular image says nothing about scan integrity, roof lean or existence in an earlier year.

| ID | Domain | Gap | Repair or investigation | Constraint | Evidence | Pass | Result |
|---|---|---|---|---|---|---|---|
| B01 | Coverage | 192 crossing or beyond image | Expand four windows and isolate one case | Preserve all records | coverage.json | 1 | 1,391 inside, 0 edge or outside |
| B02 | Imaging | Opaque damage escapes alpha checks | Trace native scan bands and add one source-pixel safety margin | Leave source intact | R1B_TILES | 1 | 5 bands affect 61 records in 1924 |
| B03 | Framing | 28 close-ups cut through 7 selected shapes | Derive zoom from target dimensions and camera scale | Keep framing common to both halves | pairs.json | 2 | No more target clipping in 820 rerenders |
| B04 | Selection | Single-pixel lines difficult to see | Add contrasting dark halo and orange stroke in plan only | No X-ray highlight in massing | R1B_INDEPENDENT | 2 | Selection visible in 162 of 162 final BX/BK panels |
| B05 | Time | Standing building over later courts | Join permit on BIN and lot, inspect sequence, withhold | No invented end date | bristow.json | 3 | Ten states withheld across both pilots |
| B06 | Inspection | Three Queens former/current cases overlap | Inspect rings and intersections under both dates | Retain all states | R1B_FINAL_QN | 3 | Three unresolved pairs, one shared BIN |
| B07 | Imaging | 1951 Manhattan discontinuity | Exclude raw rows 540–546 plus interpolation margin | No registration claim | union_pass3.csv | 3 | 21 affected polygons and 18 new comparisons |
| B08 | Interaction | Fit left cyan edges under the toolbar | Reserve screen space in Coverage mode | Repeat both viewports | R1B_INDEPENDENT | 3 | 64 inspection captures without control overlap |

**Footprints.html** contains 838 pairs for 252 distinct records. Each left half uses the original tiles sampled independently for the comparison camera. The right half is the actual WebGL canvas after selection. All 192 formerly incomplete records have four years. Another 60 records receive 70 affected-date checks. Across both groups the 61 and 21 scan intersections involve 70 distinct records, with 12 common to both years. A clipped neighborhood at the edge can leave dark padding around a fully visible selected footprint. Neither the first nor the final paired inspection is a blind independent historical acquisition.

The final AI inspection covered [162 Bronx and Brooklyn pairs](R1B_EDGE_BX_BK.md), [320 Union Square pairs](R1B_EDGE_MN_QN.md) and [356 Astoria pairs](R1B_FINAL_QN.md). This includes an early miss caught by the Manhattan reviewer. The [independent screen checks](R1B_INDEPENDENT.md) located 956 of 957 mask transects at the original threshold. One pale pink crossing remained visible at a secondary threshold. A transient loading timeout during a burst of clicks on the second build cleared in an isolated replay. No physical device or community acceptance was recorded.

## Final private build checks

* The normal and review TypeScript and Vite builds passed. Vite warned about a chunk above 1,800 kB. Research passed 22/22, Wave 6 passed 5/5 plus 11/11, Policy v2.0 passed 279/279 tiles including all five zero-window cases, and pytest passed 133 tests with one dependency deprecation warning. The policy budget covers the release tree only.
* All 104 main comparison frames ran without console or page errors. All 40 image transport checks beat their negative controls, with a minimum correlation of 0.96062. The three galleries and standalone comparison app also ran at 390 × 844 and 1440 × 900 with no browser errors. The app was served from loopback with other requests blocked. Managed Chromium restricted direct file navigation.
* Detailed pilot draw counts in capture order were 69, 69, 141, 168 in the Bronx and 190, 104, 124, 226 in Brooklyn. Both LP-00821 and LP-01963 were selectable in 3D and on the minimap. The Arch displayed the window lock. No console or page errors or default 2K requests were recorded.
* In the [revised Bronx views](../ethics/CHARLOTTE_R1B_INTERNAL_REVIEW.md), the shared base photo and omitted models make the foreground in 1940 and 1977 look almost identical. Brooklyn’s 1924 Arch shadow and the gray margins of the modern overview need separate controls. Sparse coverage and the limits of the aerial remain visible. These are inspection views.

## Safety, scope and replanning

The release tree and eight protected paths remain unchanged. The public Pages and R2 hold, ADR-019, model exclusions, Sanborn cutoff, zero unsupported accusations and zero window alpha remain in force. No external messages, uploads, GPU runs or vault transfers. The prior [South Bronx packet](../ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md) is marked superseded. Check the [review log](../ethics/P3_REVIEW_LOG.md) before any future use.

1. **BX** — Seek a completion record for 201202867, an independent 1425 certificate and dated 1565 parcel transitions. Keep the disputed presentation separate from the invitation.
2. **BK** — Recover a survey tying plate 51 to stable street corners and an independent Arch shadow control. Resolve the designation ID and verify both sides of the museum seam.
3. **MN** — Obtain another acquisition outside the 1951 scan family and pre/post-regrading sections. Reserve unseen controls before fitting. Date the sculpture base and grade separately.
4. **QN** — Resolve the overlapping pairs with dated polygons, parcel changes and separate storefront evidence. Test the shared-lot case from both sidewalks and preserve contrary matches.
5. **Platform** — The private combined tree is 64.91 MiB before optional 2K textures, over the 45 MiB release limit. The optional 2K tier adds 25.48 MiB. Test on-demand per-site data and independent restoration on a second host. Continue real-device, temporal, accessibility and visual gates before a round decision.

See [replay instructions](R1B_REPLAY.md) and the [six-round program](PROGRAM.md).
