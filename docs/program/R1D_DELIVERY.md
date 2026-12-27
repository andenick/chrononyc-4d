# R1D · Private delivery and recovery

This check covers the four comparison routes, their static files and what a reviewer sees when files fail. It does not approve dates, historical geometry, registration, community review or publication. Cloudflare Pages and R2 remain held. No Drive upload.

## Final private replay

The [full distribution](../../research/r1/fourth/delivery/full.json) passed 17/17 flows. The [compact distribution](../../research/r1/fourth/delivery/compact.json) passed 18/18, including the extra scene pin test. Across the pair all 17 injected failures recovered on one retry, both race checks passed, and all 16 normal routes showed the requested year. Each distribution logged five expected Chromium resource errors for the deliberate HTTP 503 responses. There were zero unexpected console errors and zero uncaught page errors.

### First view, 1924

The table shows local response bytes for independent route entries at either width. Summing four cold navigations counts the shared shell four times. A cached real session will have a different total.

| Area | R1C requests | R1C bytes | Full, 7 requests | Compact, 3 requests | Compact reduction vs R1C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Charlotte Street | 15 | 9,978,414 | 3,004,831 | 1,670,354 | 83.3% |
| Eastern Parkway | 16 | 10,959,169 | 3,246,052 | 1,911,573 | 82.6% |
| Union Square | 11 | 10,785,596 | 3,169,387 | 1,834,908 | 83.0% |
| 33rd St at 31st Ave | 11 | 9,562,347 | 3,263,812 | 1,929,319 | 79.8% |
| Four cold entries | 53 | 41,285,526 | 12,684,082 | 7,346,154 | 82.2% |

For these four entries the full build used 69.3% fewer initial bytes than R1C. The compact route requested just its HTML shell, one area JSON and the 1924 image. Both now defer a new image fetch until a switch. The first 1951 switch added 851,542–1,001,448 bytes. Entering swipe added 2,202,756–2,624,194 bytes for 2024. Leaving swipe reused 1951. Returning to 1924 fetched it again, consistent with two retained references. No direct GPU memory measurement was taken.

### Local elapsed milliseconds

Medians with observed minima and maxima, eight clean flows per column. The retry row uses eight full and nine compact faults. R1C provided no retry. Scheduling and concurrent browser work varied on this shared machine, so these numbers cannot establish a speedup.

| Event | R1C | Full | Compact |
| --- | ---: | ---: | ---: |
| First ready view | 1626.5 (1062–2009) | 2138 (1606–2497) | 1536.5 (1136–1824) |
| Switch to 1951 | 270 (197–376) | 638.5 (492–1062) | 559.5 (384–1226) |
| Enter swipe | 398 (248–515) | 1047.5 (596–1240) | 1001.5 (522–1228) |
| Back to photo | 86.5 (64–126) | 181.5 (118–479) | 197 (98–274) |
| Revisit 1924 | 89 (67–198) | 558.5 (460–1032) | 556 (433–738) |
| Retry to ready | Unavailable | 621.5 (170–952) | 773 (272–1310) |

### Visual checks and limits

The final builds had equal parsed scene objects for each area, despite different JSON serialization. All 34 referenced assets matched by path, length and digest. All 33 common central canvas crop digests agreed. The 16 first and 1951 crops also matched R1C. The complete screenshot hashes can differ because of elements outside the central sample. These checks do not establish pixel identity everywhere or historical accuracy.

In the mobile captures, Astoria's missing box led to a recovery page with Retry. A pending 1951 request highlighted 1951 below an empty display, then the 1996 frame held after cancellation. Union Square withheld the incorrect color photograph, and retry restored the monochrome mosaic with its visible scan gap. The Brooklyn error panel partly covers the plaza. I used the active model count and the single replacement GLB request to check recovery. The screenshot alone cannot prove the Arch opening is correct.

The full route validates scene structure. Only the comparison package pins the scene digest to its shell in this test. Hash agreement is relative to those local inputs. The test does not establish the origin of the shell, test persistent outages or authorize publishing the data.

## Failures reproduced first

The [R1C replay](../../research/r1/fourth/delivery/baseline.json) missed delivery or recovery gates in all 16 flows. The eight normal routes opened, but each fetched all five references, including the 1947 PNG map, before a reviewer asked to change year. Four pilot views also fetched every special GLB. Of eight injected faults, none offered a retry. In one mobile Union Square test, a valid 2024 WebP replacing the 1924 response **displayed modern color imagery under a 1924 label**. The central sample had 39,082 colors versus 226 on the clean 1924 frame. This was a controlled substitution on the local route.

Two regressions survived early rewrites. [Removing box from otherwise parseable Astoria JSON](../../research/r1/fourth/delivery/initial-regression.json) left an empty panel, an iterable TypeError, and no retry at 9.9 seconds. In the [next compact build](../../research/r1/fourth/delivery/stale-selection.json) a delayed 1951 fetch cleared the 1924 photo correctly but left 1924 selected under the 1951 caption. The driver now holds this response open and checks selection while the request is pending.

## Defect and decision log

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D01 | Transfer | All references eager | Load the requested photo first | Preserve map as a separate source | Delivery | R1D | 8/8 cold routes per build request one reference and zero GLBs |
| D02 | Texture reuse | Old app hid switch cost by preloading | Switch 1924 → 1951 → swipe → photo → 1924 | Bound retained references | Delivery | R1D | Additional image requests 1, 1, 0, 1 respectively in every clean flow |
| D03 | Scene recovery | Missing scene or missing box broke entry | Guard scene before canvas and show retry | No inferred extent | Area data | R1D | Astoria 503 and missing box each recover with one additional scene request |
| D04 | Reference identity | Valid image for wrong year displayed | Verify source bytes and clear failed plane | Never display stale pixels | Provenance | R1D | 4 image faults per build, zero draws and blank displayed year until retry |
| D05 | Landmark recovery | Missing Arch could block the entire view | Withhold failed shape, preserve image and other models | No fallback solid in passage | Model delivery | R1D | Arch 503 and reservoir swap each leave 1 active model, restore 2 with 1 GLB |
| D06 | Navigation | Pending year and highlighted button disagree | Update selection before loading, abort obsolete request | No stale overlay | UI | R1D | Pending 1951 with 0 draws, cancelled 1951 fetch and identical 1996 central pixels after release |
| D07 | Compact packaging | Changed scene bytes can still parse | Pin the exact scene revision in the compact distribution | Local data only | Integrity | R1D | Adding 1 space to Union Square scene triggers recovery before load, one retry succeeds |

## Replay

Run from the checkout with Playwright, Chromium and Pillow installed. Supply existing private static roots. Use fresh capture directories outside both the checkout and builds. The compact input is the comparison-only directory with external review files.

```sh
.venv/bin/python scripts/qa_r1d_delivery.py "$R1C" "$CAPTURES/before" --baseline
.venv/bin/python scripts/qa_r1d_delivery.py "$FULL" "$CAPTURES/full"
.venv/bin/python scripts/qa_r1d_delivery.py "$COMPACT" "$CAPTURES/compact" --pinned \
  --reference "$CAPTURES/full/measurements.json"
```

The [driver](../../scripts/qa_r1d_delivery.py) verifies all 20 local image hashes against the input scenes before routing. R1D builds also verify hashes for nine pilot models and five landmark studies. Each flow gets an offline Chromium context, blocked service workers and an intercepted HTTPS origin. A reserved invalid hostname resolves only through the local file handler. Faults modify the first matching response in memory. The baseline flag records failures without failing the process. Final runs exit nonzero on any unmet assertion. Use `--only stale` or `--only incomplete` for focused diagnosis without the reference argument.

Use the reference comparison on the same machine and browser version. It checks verified assets and central canvas crops from matching area, width, case and step. Recovery screens before canvas creation have no image sample. Different machines and drivers may rasterize a frame differently. A digest mismatch calls for inspecting both captures before assigning a cause.

The comparison uses 1440 × 900 at DPR 1 and 390 × 844 at DPR 2 with touch emulation. Bytes are uncompressed local response file lengths including shell and scene. Timings run from navigation or control action through the ready state and two animation frames, before screenshot capture. Retry starts at the click, excluding fault detection and user reaction time. Browser startup, screenshot encoding, network conditions and physical phone GPU behavior are outside the measurements. The clean measurements are single samples per area and width on a shared VM using software rendering.

For missing references the driver checks the canvas state, displayed year, draw count and a lower image strip clear of the alert. A blank strip alone cannot establish a blank frame. For racing responses it compares a central crop before and after releasing the intercepted response and checks Chromium's cancellation event. The draw counter is the current Three.js pass. The model count reports active special meshes, not ordinary outlines. Screenshot digests and local filenames are retained for inspection. Pixel files stay in private scratch.
