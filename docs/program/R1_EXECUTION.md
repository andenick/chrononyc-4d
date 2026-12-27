# R1 inspection build · 27 December 2026 UTC

**0 of 6 accepted. The goal remains active.** The same private comparison viewer now opens Charlotte Street, Eastern Parkway, Union Square and Astoria at 33rd Street and 31st Avenue. The eight detailed pilot captures and 104 comparison frames expose discrepancies. **All 48 historical camera families remain open.** No historical geometry was approved from these checks.

## Using this checkpoint

Open the private `ChronoNYC-R1.html` in a WebGL 2 browser. Select an area, compare its reference against outlines or swipe across years, then search a BIN or inspect the 3D massing. Change the record date separately from the source year. Dark ground beyond the source plane means no image coverage. Disputed items are optional. The portable version contains the comparison mode. The companion Viewer ZIP also has the detailed 3D Bronx and Brooklyn pilots. Extract it and follow its local server instructions. Public hosting remains held.

Open `Review.html` to compare captured pairs without WebGL. Choose an area, image or comparison and screen size. Tap to enlarge. **Challenge a view** lists the camera, evidence to seek, negative test and acceptance rule. It links 80 proposed checks to the 48 planned families. Choose a related archive entry, write a discrepancy and download the private JSON note before closing the page. It carries the two original frame hashes. Browser drafts are temporary, and no note can approve a case. Use the archive search below the form to examine supporting observations and gaps. The gallery contains resized JPEGs. Use the four area-specific lossless PNG archives for measurement.

If local HTML navigation is blocked, serve just the two documents in an otherwise empty folder with `python -m http.server 8791 --bind 127.0.0.1` and open the local page. The cloud browser blocks direct file navigation. Testing used local HTTP and isolated browser responses with external requests disabled. No signed portal, physical phone or public website was tested.

## What changed and what remains disputed

The historical layers use NYC OTI 1924, 1951, 1996 and 2024 mosaics, cropped and projected for this review under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The USGS Central Park and Brooklyn **1947 editions** use 1941 and 1940 photography respectively. The dates of photography, roads and publication differ. Source vintage, modeled interval and current parcel identity answer different questions.

| Area | Records | Inside / edge / outside image | Test that changes the next build |
|---|---:|---:|---|
| Charlotte Street | 183 | 164 / 5 / 14 | Reconcile deeds and historic lot changes before locating the three 1565 proxies. A school roof pattern repeats, but its light edge moves 15–16 screen pixels. Obtain separate ground and roof controls. |
| Eastern Parkway | 96 | 76 / 3 / 17 | Separate BIN 3029669 for investigation. Keep both conflicting city addresses. Resolve the early library-site slab, reservoir, colonnade and fountain from dated surveys. Measure Arch shadow with independent light control. |
| Union Square | 313 | 249 / 64 / 0 | Correct for image seams using unseen controls. Test a 7.27 m retired shape against pre- and post-regrading surveys before placing the pavilion and monuments. |
| Astoria | 799 | 710 / 89 / 0 | Check all four street returns and the shared-lot addresses. The 6.19 m bay is smaller than early alignment errors. Resolve the approximately 12 m 1924 road-axis discrepancy before tracing a doorway. |

These 1,391 records include alternate states, points and held candidates. The table measures intersection with the rectangular image plane. Interior seams, shadows, dated demolition, occlusion and independent evidence still need separate review. The current cut retains the outlier for traceability. The [coverage replan](R1_OUTLIERS.md) separates 1,390 core records from the disputed site and proposes 232 plus two z18 tiles per epoch. This larger mosaic has **not** been built or accepted.

### Evidence and independent inspection

* [Archive investigation](R1_ARCHIVES.md) records 178 entries. Of the 64 inquiries, 37 yielded a relevant observation, nine only metadata, 14 unresolved results, two rejected controls and two policy holds. A review block prevented a grouped request involving restricted NYPL imagery. NYPL metadata and separately acquired USGS maps were used within their scopes. No historical completeness claim is possible.
* [New archival work](R1_FOLLOWUP.md) lists 73 pending and seven held checks. [Transit findings](R1_TRANSIT.md) distinguish Boston Road surface service from the subway beneath Eastern Parkway. Both proposed track alignments remain Class C. Neither exact operating intervals nor removal dates are established.
* [Aerial register](R1_AERIAL.md) documents 264 expansion tiles, 279 modern curb records and the failed registration attempts. [Close-range review](R1_CHALLENGE.md) compares shuffled native samples with the viewer. Four fine-scale claims failed. The reader knew the study areas. The samples came from the same source families as the viewer.
* [Pilot investigation](R1_PILOTS.md) reconciles 515 omitted dossier records and 2,368 dependent instances. Seven disputed building states are hidden from ordinary pilot display. The 2015 tree census cannot supply earlier planting dates. Ambiguous terrain and unsupported water effects are withheld.
* [Bronx and Brooklyn visual audit](R1_VISUAL_BX_BK.md) and [Manhattan and Queens before and after checks](R1_VISUAL_MN_QN.md) preserve the failed cases. Repeat on a new candidate when a layer, camera or asset changes.

## Kaizen correction register

| ID | Domain | Observed gap | Repair or experiment | Constraint | Evidence | Stage | Measured result |
|---|---|---|---|---|---|---|---|
| R1-01 | Routing | New area routes defaulted to Charlotte | Route by validated area in review mode | Private scope | qa_r1_review | Inspect | 4 routes × 2 widths |
| R1-02 | Shape | Box approximations intersected neighbors | Rebuild private Bronx walls from source rings | Preserve time and IDs | ranches.json | Correct | 144 rebuilt, 42 introduced overlaps removed, minimum footprint IoU 0.9999948 |
| R1-03 | Visibility | Culling boxes missed vertices | Refit private boxes after rebuilding walls | Monument alpha stays zero | bounds.json | Verify | 179 BX and 96 BK changed, all 279 checked |
| R1-04 | Selection | Manhattan highlight showed through a nearer roof | Use depth testing and camera from park side | Preserve conflicts | Visual MN/QN | Verify | Rechecked BIN 1017788 on both layouts |
| R1-05 | Identity | Two Queens addresses collapsed onto one lot | Separate 30-94 from 30-98 and 32-17 aliases | No door inference | Visual MN/QN | Verify | Distinct 4430931 and 4430932 |
| R1-06 | Imagery | Swipe wasted motion on margins | Clip to visible image width | Keep layer years explicit | transport.csv | Verify | 40 matching crops, minimum correlation 0.99313, flipped and shifted negatives separated |
| R1-07 | Size | Default PNG inspection tree exceeds 45 MiB | Separate lossless WebP trial | Preserve source bytes | compact.json | Experiment | 49.37 to 43.13 MiB, 12 exact decoded RGBA matches, 24 smoke frames |
| R1-08 | Review | Frame count could conceal duplicated or missing views | Reject altered slots and promoted records | No self-approval | test_r1_outputs | Verify | 104 distinct slots, 48 open checks |
| R1-09 | Recovery | Inspecting only a working directory hides missing inputs | Export tracked source, reinstall offline, restage | Reuse pinned private imagery | restore.json | Verify | 413 default files and portable comparison HTML byte-identical on this VM |

The private meshes still include provisional roofs, materials and entrances. The private PNG candidate is over budget. The optional 2K tier adds about 25.5 MiB and is outside both default totals. A separate cold host, raw acquisition recovery, real device traces and full historical verification remain outstanding.

## Replay

Use a clean checkout, Node with the locked viewer dependencies, GDAL CLI, the project Python environment with Shapely 2.1+, NumPy, pyproj, OpenCV, Pillow and Playwright, local Chromium and ImageMagick. Set `RUN` to a **new** unsynced private directory outside the checkout. Prepare `AERIALS` as in [R1_AERIAL](R1_AERIAL.md). Place the two [USGS GeoTIFFs](R1_VISUAL_BX_BK.md) under `ARCHIVES` with the filenames `CENTRAL` and `BROOKLYN`. The stager checks their pinned digests. Use absolute paths. The optional 2K pack is built separately.

```sh
set -eu
export PYTHONPATH=src
mkdir -p "$RUN/QA"
(cd viewer && npm ci && npm run build -- --mode review --outDir "$RUN/inspection")
python scripts/r1_review.py "$RUN/inspection" "$AERIALS" "$ARCHIVES"
python scripts/r1_archives_check.py
python scripts/r1_candidate_audit.py "$RUN/inspection" "$RUN/QA/private-build.json"
python scripts/r1_extent_audit.py "$RUN/inspection" "$RUN/QA/extents.csv"
(cd viewer && node build-review.mjs "$RUN/inspection" "$RUN/ChronoNYC-R1.html")
python scripts/qa_r1_review.py "$RUN/inspection" "$RUN/frames"
python scripts/r1_frame_check.py "$RUN/inspection" "$RUN/frames" "$RUN/QA/transport.csv"
python scripts/r1_gallery.py "$RUN/frames" "$RUN/Review.html"
python scripts/qa_r1_offline.py "$RUN"
python scripts/r1_compact.py "$RUN/inspection" "$RUN/compact" "$RUN/QA/compact.json"
```

Both ordinary and private Vite builds passed. Vite warns about the size of the optional Spark chunk. The four baseline gates passed with 22 research artifacts, 5 schemas plus 11 findings, 279 policy tiles including five zero-window locks, and 122 pytest cases. The browser reported zero console or page errors across 104 comparison captures and eight detailed pilot views. Comparison captures used 1–3 draws. Pilot draws were 69/69/141/168 in the Bronx and 190/104/128/226 in Brooklyn. LP-00821 and LP-01963 were picked through both 3D and the minimap. Screen correlation only measures whether source pixels reached the expected part of the canvas.

## Next decision

Start with the [32 P0 follow-ups](../../research/r1/followup/queue.csv), keeping their access restrictions. Acquire the larger windows in bounded requests, preserve the existing failure cases and reserve new independent controls before adjustment. Repeat the full affected matrix after each change. A second environment must test restoration. Physical device, independent human and [South Bronx review](../ethics/P3_REVIEW_LOG.md) decisions are still absent. No public Pages or R2 deployment, Drive transfer, outreach, GPU execution or cold-vault execution occurred. Keep the [six-round plan](PROGRAM.md) open.
