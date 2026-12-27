# R1F · Graphics loss, recovery and rotation

This is private browser QA for the four comparison areas. It checks whether a recovered image, model and selection agree with the requested view. It cannot establish historical accuracy or authorize publication.

## Verified replay

The [compact package](../../research/r1/sixth/resilience/final.json) passed **12/12 flows**. Chromium emitted 15 trusted loss events and 15 trusted restoration events. The browser and interface agreed about the loss on all 22 paused observations, including changes made during an outage. All 15 recovered frames matched the central pixel sample for the intended view. The replay stored 81 viewport PNGs privately and verified their hashes. There were no console errors or uncaught page errors in this suite.

| Comparison | What I checked |
| --- | --- |
| Eastern Parkway | The 1898 Arch study returned twice at each size with the same 1924 photo, date filter and selected geometry. With the 1898 file held back, choosing the 1941 Library during loss restored the Library study. Releasing the old Arch request did not change its pixels. |
| Union Square | The driver held the first 1951 response. When 1951 was still requested, the app cancelled the original and fetched it once more after restoration. In a separate flow, selecting 1996 while paused fetched 1996 after restoration. Releasing the old response did not replace the new image. Both final views matched a subsequent deliberate redraw. |
| Astoria | The 120 m plan retained a horizontal span of 119.9642298 local scene metres, calculated as twice the reciprocal of the orthographic projection’s first coefficient. This equals the scene’s declared span. The measured buffer changed from 780 × 810 to 992 × 646 and back. Rotating while paused then restoring matched the healthy landscape pixels. A two-contact pinch changed the image without changing page scale. The new crop survived a further loss. |
| Charlotte Street | The 1924 and 2024 swipe returned at 37% with two draws. The visible boundary and sampled contents agreed with the pre-loss frame. |

In the six image and model interruption tests, Chromium reported cancellation of the held transfer. Releasing it exercises the delayed response path. This does not imply its contents reached the decoder. The Queens span is a rendering consistency check. It cannot verify geodetic alignment to an independent survey.

The same final builds also passed the [delivery](R1D_DELIVERY.md) suite, 17/17 full and 18/18 compact, and the [mobile](R1E_MOBILE.md) suite, 7/7. All 34 asset hashes and 33 shared delivery samples matched. Each delivery run had five intentional HTTP 503 diagnostics and no unexpected errors. Across four separate 1924 openings, the local response bodies totaled 12,921,494 bytes full and 7,581,418 compact. No network throughput was measured.

## The failure

In the [R1E comparison package](../../research/r1/sixth/resilience/r1e.json), **all ten original flows failed**. While the browser reported an actual lost WebGL context, the desktop Brooklyn 1898 study still advertised a ready scene, 1924 image, two draws and one active model. No pause warning appeared. The central screenshot sample dropped from 571 colors to one. After a trusted restoration event the sample was still a single color. Using the zoom button produced a new frame. The phone showed the same failure, starting from 633 colors.

In both Union Square sizes the interrupted 1951 transfer could leave the canvas marked ready for 1951 with zero draws. In four interruption runs and the mobile rotation run the readiness gate still had no valid frame after 13 seconds. The remaining five runs reached a ready flag with wrong pixels. These observations are why the replay checks rendered samples and live WebGL state alongside the interface.

## Defect and decision log

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-G1 | Disclosure | Ready claim on a blank surface | Expose a pause alert and retain user intent separately | No stale displayed year, geometry or pose | Graphics lifecycle | R1F | Every loss shows zero draws and meshes, empty year, busy state and visible warning |
| F-G2 | Landmark | Recovered data without a rendered Arch | Rebuild after renderer restoration | Preserve active 1898 study and independent 1924 reference | Brooklyn | R1F | Two consecutive recoveries at both sizes match the prior sample |
| F-G3 | Imagery | Late response can satisfy an obsolete selection | Cancel the pending request and use the latest year | Suppress stale imagery | Union Square | R1F | Two unchanged 1951 selections and two changes to 1996 yield four correct redraws |
| F-G4 | Camera | Dimensions change while graphics are unavailable | Recompute buffer and orthographic projection after resize | Keep nominal 120 m framing | Astoria | R1F | Projected span within 0.000001 scene metres of the plan and matching healthy crops |
| F-G5 | Comparison | Losing the second texture or divider | Recover both passes and split setting | Separate source years | Charlotte Street | R1F | Two draws with a 37% split and matching pixels at each size |
| F-G6 | Input | Zoom can conceal a missing initial redraw | Check image before input and then zoom separately | Preserve camera state | Interaction | R1F | Six changed samples and six matching inverse samples, plus one recovered pinch |
| F-G7 | Models | Older pending geometry arrives after another study | Retain the latest milestone and cancel obsolete GLB | Never substitute an earlier Arch for a Library study | Brooklyn | R1F | Both late Arch responses leave the 1941 study pixels and selection unchanged |

## Reproduce privately

From the checkout, supply local static comparison roots and new output directories outside the checkout and builds. The earlier receipt covers the five original scenarios at two sizes. The mesh interruption and two-contact pinch were added after inspecting that failure.

```sh
.venv/bin/python scripts/qa_r1f_resilience.py "$R1E_PACK" "$CAPTURES/before" --baseline \
  --only study --only during --only superseded --only fixed --only swipe
.venv/bin/python scripts/qa_r1f_resilience.py "$R1F_PACK" "$CAPTURES/resilience"
```

The [driver](../../scripts/qa_r1f_resilience.py) uses a fresh offline Playwright context per flow and fulfills a reserved invalid origin from private files only. It obtains the active canvas's WebGL2 context, then calls the browser's `WEBGL_lose_context` extension. The observer records event trust, `isContextLost()` and cancellation of the loss event. Loss and restoration are explicitly requested. The application must redraw automatically after the browser restores graphics.

The desktop viewport is 1280 × 720 at DPR 1. Mobile is 390 × 844 at DPR 2, with an 844 × 390 landscape layout for the Queens plan. A viewport screenshot is sampled over 20–80% of canvas width and 36–66% of height. Ready checks require a positive draw count under 250, a live correctly sized drawing buffer, the requested year and more than 24 distinct sample colors. The digest must match its healthy counterpart or a separate redraw of the same requested content. The full PNG digest and crop coordinates accompany every sample. A screenshot containing a pause message can itself have many colors. The color count alone cannot demonstrate recovery.

Conditions are limited to local Chromium with SwiftShader. The browser generated trusted loss and restoration events. The test did not reset physical GPU hardware, terminate the graphics process or establish recovery when a browser permanently denies restoration. Browser rotation and two simultaneous touch points are emulated. No installed Firefox or Playwright WebKit executable was available. No cross-browser or physical-phone claim is made. The evidence retains file digests alongside private screenshots. Cloudflare Pages and R2 remain held. No Drive upload.

## Independent visual inspection and small-screen correction

I inspected the initial R1F replay on 19 contact sheets, with all 236 PNGs represented exactly once. The split was 35 full delivery, 37 compact delivery, 83 mobile and 81 graphics recovery captures. I reopened uncertain cases at native resolution. These are views of the same comparison app in different states. They do not supply independent dates, footprints or aerial registration.

**A passing mobile focus test missed a hidden selection.** At 320 × 568 with 150% text, the date and location warning entirely covered the bright outline for Queens BIN 4009053 in the 1947 edition map with a 1941 record filter. The same layout obscured the Arch crown in Brooklyn’s 1898 milestone and part of the P.S. 061 outline in the Bronx. The text and toolbar did not overlap each other. That condition alone left the map target untested.

The revised layout at widths up to 365 CSS pixels reserves rows above and below the image. I repeated all seven mobile flows with `--inventory`, checked the 83 new screenshots on contact sheets and reopened the affected views. In the 59 screens at 320 px, the caption and tools leave the study image clear. The Arch crown and the complete school outline are visible. The Queens map retains the actual warning about street offsets of tens of metres. The image shrinks to accommodate larger text, so a clear target can still be small.

| Queens map at DPR 2 | Text | Bright orange pixels before | After | Bounding box after, physical pixels inclusive |
| --- | --- | ---: | ---: | --- |
| 320 × 568 | 100% | 470 | 280 | x 308–331, y 251–282 |
| 320 × 568 | 150% | 0 | 215 | x 310–329, y 288–313 |
| 390 × 844 | 100% | 690 | 690 | x 364–415, y 370–439 |
| 390 × 844 | 150% | 690 | 690 | x 364–415, y 370–439 |

For each `astoria_33_31-W-H-S-map.png` I counted exact RGB `(255,114,41)` pixels in a 130 × 160 px rectangle centered at (320,273) or (390,405) in the original PNG. Coordinates start at the top left. Before correction at the smaller size, the 100% bounding box was x 302–337 and y 248–297. The 150% sample contained no near-orange pixels either, using red ≥230, green 80–145 and blue <75. Rows 380–397 below the warning matched across text sizes. This is evidence of obstruction. Exact color counts are renderer-specific. They cannot measure correct historical placement.

To trace the 320 × 568 enlarged-text comparison, the SHA-256 prefixes for the private compact index and map PNG were `fbb96e0087e3204e` and `10f7f19d255f08ca` before the fix, then `9792a95c20b7deeb` and `cf7f4e9f33918252` after it. Replay with `.venv/bin/python scripts/qa_r1e_mobile.py "$R1F_PACK" "$CAPTURES/mobile" --inventory`. The final full and compact delivery replay reproduced 70 of the 72 previously reviewed PNGs byte for byte. The other two changed only in a three-pixel strip at the right edge of the Brooklyn and Manhattan desktop sidebars. I inspected both new frames at native size. The graphics replay reproduced 72 of 81 PNGs byte for byte. I compared the remaining five Bronx swipe and four Brooklyn interrupted-model frames side by side. Scroll position and control focus varied, while all nine canvas samples remained identical. The final four suites together account for 236 verified screenshots.

### Remaining visual limits

- At 390 × 844 with 150% text, the 2024 Astoria `inventory-selection` alley’s upper tip still extends under the floating caption. Its highest exact-orange row shifts from 184 to 196 at DPR 2, leaving 3,080 of 3,138 orange pixels in the 780 × 810 stage. The bend and lower end remain visible. At the same screen width the upper edge of the Arch sculpture also passes behind the caption after a deliberate zoom in `390-study-zoom.png`. Check projected endpoints and label bounds at intermediate widths in the next pass.
- At 320 px the enlarged warning can wrap a date after the year. In some `inventory-reset` frames a blue rectangle crosses earlier dates. The selected 2024 button and heading remain legible. Single frames cannot determine duration. In `boundary-2` the deliberately scrolled record can cross under sticky dates. The first and final lines remain reachable at different scroll positions.
- “Selection withheld” for 1924 Astoria and 1951 Union Square and “No geometry” for 814 Ritter Place are explicit exclusions. Blank canvases during induced outages have pause or retry notices. These differ from the hidden Queens outline on a loaded, eligible view. I saw no unexplained blank healthy view or stale image after recovery.
- In `390-fixed-lost-landscape.png` the paused drawing surface is white after rotation, despite the surrounding dark theme. The warning remains legible. The Union Square sidebar can still say “Checking the requested layer” while paused or “Visible scan gaps” while the missing image is hidden. Those messages should follow the primary pause or retry state.
- Some 1951 crops visibly blur at the 85 m Brooklyn and 120 m Queens settings. The white area in the 1924 Union Square scan and other mosaic seams remain source limitations. Restoring those pixels faithfully adds no evidence for a building, alignment or event.
