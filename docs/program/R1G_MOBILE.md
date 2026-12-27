# R1G · Visible selections on phones

The R1F replay showed two real obstructions at 390 × 844. The floating date card covered the Arch crown after one zoom and the north end of a selected Astoria street centerline when text was enlarged. Rotating the phone also brought the toolbar over the selections. [The failing run](../../research/r1/seventh/mobile/r1f.json) triggered at least one check in each of eight flows. A successful draw or a readable record alone could miss these problems.

## What changed

- At 390 × 844 the Arch study keeps the 390 × 405 CSS pixel canvas. An inline caption moves the date and source into the clear margin above the crown. In the enlarged 1898 study its lower edge is near physical row 106. The crown begins at row 111 after one zoom. This is a narrow margin. Shorter phones and landscape close-ups reserve separate rows for the date and controls.
- Tall portrait phones use compact controls over the margins of inventory views. The 390 × 405 canvas remains intact for inventory, aerials, the USGS map and the 120 m fixed plan. The earlier 320 px layout still reserves rows for all modes. The 568 × 320 and 844 × 390 landscape views reserve rows for details. Larger type can wrap in the 844 px header and all five dates remain in the sidebar.
- A lost WebGL drawing buffer stays in layout but becomes invisible until recovery. The notice now reports the pause and suppresses old source claims. A missing or unverified image also clears the image note and offers retry. The existing controls still accept a new year during a pause.

### Regression caught during inspection

My first layout put every inventory view inside the new grid. On entering inventory the browser measured zoom against the old canvas, then shortened the drawing area. The 390 px Queens example would span about 140.56 m instead of the expected 108.79 m. The line was legible and centered, yet the comparison scale was wrong. I retained the original portrait inventory canvas with a more compact caption and retested the same selections. The camera calculations and reconstruction data are unchanged.

The [featured 2024 checks](../../research/r1/seventh/mobile/inventory.json) open each area on the 1924 photo and enter Modern records directly at 390 × 844. Each score comes from the original image projected with `scripts/r1e_projection.py`. Outline agreement is the fraction of tested line pixels within three physical pixels of orange. The test excludes the top and bottom margins, so it complements the separate full-canvas obstruction check.

| Featured record | Image correlation before | After | Outline agreement before | After |
| --- | ---: | ---: | ---: | ---: |
| Queens · 31 Avenue | 0.16810 | 0.99980 | 79.098% | 100% |
| Bronx · 1679 Southern Boulevard | 0.91579 | 0.99979 | 74.513% | 100% |
| Brooklyn · 25 8 Avenue | 0.99954 | 0.99962 | 100% | 100% |
| Manhattan · Union Square Park | 0.99620 | 0.99914 | 100% | 100% |

The first revised layout also passed the visibility and study checks but [failed two of the twelve recovery flows](../../research/r1/seventh/mobile/grid-regression.json). At 390 px the Arch shifted by roughly one or two physical pixels after graphics recovery despite matching client dimensions. The Library sample also changed after a new draw. A different caption line height, integer canvas height and replacing visibility with opacity each failed the same exact-image test. Returning the drawing surface to its original position and size restored matching samples in [both affected cases](../../research/r1/seventh/mobile/recovered.json). The Arch sample SHA-256 prefix `1b26b4e6b13e` matched before loss, on both restores and after reversing the zoom. The Library prefix `5e7b68844aba` matched after recovery, after the delayed response and after redraw. All 12 recovery flows passed. The comparison threshold remains exact.

The 62-view camera test ran before this last study change. It never activates the study layer. The packaged scenes remain byte identical. All 62 projected frames passed, with a minimum image correlation of 0.99810. Every outline tested matched within the three-pixel threshold. The largest reported plan span discrepancy was 0.000001 m. This compares two calculations using the same framing data and gives no independent survey precision.

## How the obstruction test works

[The driver](../../scripts/qa_r1g_mobile.py) opens the private comparison build through offline Chromium routes. It tests 320 × 568 and 390 × 844 at DPR 2, rotates each viewport and repeats at 100% and 150% stylesheet text. It captures a normal frame, then a reference with only the date card, compass and tools hidden by CSS visibility. Those elements still occupy their original space. In the canvas crop it counts selected-color pixels changed by the overlays. It also rejects an absent selection or a selection touching the canvas boundary.

For the Bronx and Brooklyn inventory examples the projection check above uses the featured outline. The separate obstruction replay uses three specific targets.

- The 1898 Brooklyn Arch milestone appears over a 1924 aerial. Warm clay pixels on the monochrome photo isolate the selected model. The driver taps zoom in once.
- The 2024 Queens inventory alley `inkn-q76z-106988-0` is a mapped street axis. Exact orange pixels identify its stroke. The upper endpoint begins at row 184 of the DPR 2 portrait canvas. At 150% text the old card extended to approximately row 195. The revised card ends at row 133.
- The Queens 1947 map edition uses a 1941 record filter for BIN 4009053. Its warning about street offsets remains visible. Orange on this map represents the selection only. It cannot establish an entrance or parcel location.

## Results and decision log

[The revised run](../../research/r1/seventh/mobile/final.json) passed 8/8 flows. All 20 target comparisons had zero obscured pixels. I reviewed the normal frames side by side on private contact sheets and reopened enlarged cases at native size. The screenshots show smaller models in some views. Pixel counts are a visibility check within each frame, so a smaller model is no evidence of a dimensional change.

| View | Text | Arch pixels hidden before | Alley pixels hidden before | Arch pixels visible after | Alley pixels visible after |
| --- | --- | ---: | ---: | ---: | ---: |
| 390 × 844 | 100% | 2,401 | 0 | 150,537 | 3,138 |
| 390 × 844 | 150% | 39,434 | 58 | 150,537 | 3,138 |
| 844 × 390 | 100% | 31,354 | 176 | 75,262 | 1,805 |
| 844 × 390 | 150% | 39,455 | 267 | 34,156 | 1,412 |
| 320 × 568 | 100% | 0 | 0 | 41,376 | 1,456 |
| 320 × 568 | 150% | 0 | 0 | 31,593 | 1,157 |
| 568 × 320 | 100% | 14,075 | 76 | 43,789 | 1,122 |
| 568 × 320 | 150% | 50,587 | 519 | 37,367 | 1,269 |

The four map comparisons preserved the same unobstructed stroke counts in both builds. I saw 690 pixels at each text size on the wider phone and 280 and 215 on the narrower one. The map can be small at 320 px, especially with the offset warning expanded.

| ID | Area | Failure observed | Cause | Change | Check | Result | Limit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G-M1 | Brooklyn | Crown hidden after one zoom | Caption over model | Compact label or reserved rows | 1898 over 1924 | Clear in eight frames | Later manual zooms may crop |
| G-M2 | Queens | Stroke ends hidden | Caption and tools | Compact caption or reserved rows | 2024 alley | Clear in eight frames | Street axis only |
| G-M3 | All four | First attempt changed featured scale | Resized after camera fit | Retain tall portrait frame | Reproject 2024 | All four outlines 100% at 390 px | Shorter screens have less room |
| G-M4 | Queens | Prior 320 px map regression risk | Long warning | Keep narrow layout | BIN 4009053 on USGS | All four clear | Unverified registration |
| G-M5 | Brooklyn and Queens | Page shrank in landscape | Header forced a wider layout | Wrap navigation | 844 × 390 at 150% | Scale 1 and all dates visible | Header takes two lines |
| G-M6 | Queens | White panel after rotation | Lost drawing surface exposed | Hide surface while paused | Two trusted loss/restore pairs | Zero near-white pixels during rotated pause | Software renderer |
| G-M7 | Queens | Source details remained in a paused or unavailable view | Prior text persisted | Replace notice and clear source note | Switch to 1996 during loss, supply 1951 bytes for 1924, retry | Latest intent restores, bad image withheld, 1924 note returns on retry | Simulated local faults |

The pause test counts pixels with every channel above 245 inside the canvas rectangle. Before the change the rotated surface had 375,225 such pixels at normal text and 308,581 at 150%. The browser reports two trusted graphics losses and two restores across these two tests. The alert remains visible over the hidden drawing surface.

## Final verification

All 62 browser flows passed across the five suites. The 38 study views also passed, with at most five draws per view and no console or page errors. All four pilot and expansion areas appear in the study and projection sets.

| Suite | Passing flows | Verified PNGs |
| --- | ---: | ---: |
| Caption and selection | 8 | 50 including 20 overlay-hidden references |
| Mobile navigation and focus | 7 | 83 |
| Graphics recovery | 12 | 81 |
| Full delivery | 17 | 35 |
| Compact delivery | 18 | 37 |

I verified the hashes of all 386 PNGs across the five suites, the 38 study views and the 62 camera views. The compact copy used for the caption and graphics suites matched all 45 files in the revised compact build by SHA-256. The full and compact delivery suites agreed on all 34 assets and 33 shared image samples. Each received five intentional HTTP 503 diagnostics. Four independent desktop openings totaled 12,940,630 local response bytes in full and 7,592,174 in compact. This measures local payload size and says nothing about hosted transfer time.

## Repeat privately

Run from the checkout root with the local virtual environment. Set `PACK` to the compact private build, `FULL` to the full comparison build and `OUT` to a fresh scratch folder outside both builds and the repository. The previous R1F package should fail the first command. To check the revision use the R1G package.

```sh
.venv/bin/python scripts/qa_r1g_mobile.py "$PACK" "$OUT/occlusion"
.venv/bin/python scripts/qa_r1e_mobile.py "$PACK" "$OUT/mobile" --inventory
.venv/bin/python scripts/qa_r1e_views.py "$PACK" "$OUT/views"
PYTHONPATH=src .venv/bin/python scripts/r1e_projection.py "$PACK" "$OUT/views" "$OUT/projection.csv"
.venv/bin/python scripts/qa_r1d_studies.py "$PACK" "$OUT/studies"
.venv/bin/python scripts/qa_r1f_resilience.py "$PACK" "$OUT/resilience"
.venv/bin/python scripts/qa_r1d_delivery.py "$FULL" "$OUT/delivery-full"
.venv/bin/python scripts/qa_r1d_delivery.py "$PACK" "$OUT/delivery-pack" --pinned --reference "$OUT/delivery-full/measurements.json"
```

## Limits

The renderer is Chromium with SwiftShader. Text enlargement scales CSS pixel sizes in the test. Physical devices, other browsers, OS font scaling, arbitrary camera moves and every intermediate viewport remain untested. A user can still scroll a heading under the sticky scene. In the 390 px inventory reset a blue tint appeared over some earlier date buttons while 2024 remained selected. The captured frame establishes no duration for that effect. Some historical aerials remain blurred at close scale and the white scan gaps are visible. Neither the Arch geometry nor the 1947 map position gained independent historical confirmation from this replay. All screenshots remain private. Public hosting remains held, with no Drive upload.
