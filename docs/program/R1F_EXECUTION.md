# R1F · Original imagery and the built viewer

**R1 open. 0 of 6 rounds accepted. 0 of 48 camera families complete.** This is the sixth investigation within the first round. The strongest result is a reproducible comparison from source pixels to the running app. The most consequential new historical evidence is a city plan closing part of Charlotte Street in 1974. The photographs and the legal history answer different questions.

## Inspect the private build

Extract **Combined** into one private folder. Open `index.html` in a WebGL 2 browser, or use [loopback](R1F_REPLAY.md). Select a year and **Inspect original pixels**. Choose a window or tap the overview. **1:1 pixels** uses the reported device pixel ratio. Leave browser zoom at 100%. Tap the image to read mosaic coordinates, source tile, local pixel and digest prefix. **Right side** compares two aerial layers. **Scene** returns to the area and image year. It resets camera, selection and record filter. The separate Empire Boulevard case stays separate.

In **Comparison**, open `Cameras.html`. Pick a view, drag the divider and switch to **Difference**. Navy marks excluded samples. The magnitude is tripled for display. Scores come from lossless images before presentation compression. The source reader uses original NYC OTI XYZ 18 response bytes. This is the resolution of the delivered tiles. Original film resolution and exact photography dates remain unknown.

### What to look for

| Area | Source reader | Camera comparison | New evidence and decision |
| --- | --- | --- | --- |
| Charlotte Street | B3–C3. Compare paired roofs and streets in 1924 and 1951, then the smaller detached shapes and open land in 1996 | 700 m for context and 160 m for roof rows. The eastern vertical scan line remains visible in the wide 1924 layer | [CP22304](R1F_PILOTS.md) closes the segment from E 170th to about 115 ft south of Boston Road effective February 1, 1974. The document does not date physical removal, reconstruction or reopening. Keep the 1977 surface unresolved. |
| Eastern Parkway | B3–C3. The oval and dark Arch shadow cross adjacent views. Two bright horizontal bands cross the 1924 park south of the plaza | Use 700, 180 and 85 m. The 1951 Arch at 85 m is particularly blurry. Its shadow cannot locate the piers | [Survey accounts](R1F_PILOTS.md) separate the razed water tower from the later marker. Two plausible wall interpretations diverge by 7.16 m. The station cannot anchor the Library footprint. |
| Union Square | B3 opens on the park. Go north to B2 for the broad 1924 scan defects. The southern streets carry deep shadows in 1951 | Compare 600 m and 170 m. Much of the 1951 approach at the tighter scale is in shadow | [KU3594](R1F_ATLAS.md) identifies an elevated lamp. Three rough midblock readings per year cannot establish street geometry. No ground reference accepted. |
| Astoria | B2 includes 33rd Street at 31st Avenue. Compare the long flanking rows and apparent open strips in the early aerials | Use 560 m to find the corridor and 120 m to inspect the intersection. Roof edges remain much clearer than some curbs | [Midblock challenge](R1F_ATLAS.md) found apparent 1924 centers 10.4 m and 8.8 m right of the later mapped axis on two sections of 33rd Street. Keep both dates on the original grid. No door or street shift inferred. |
| Separate BIN 3029669 | A1. The four photos cover only a narrow strip. The sheet crop has little context | No fixed-width plan assigned | Keep both address observations. No disputed use, historic height or additional site claim. |

## Source coverage and interpretation

The [manifest](../../research/r1/sixth/native/review.json) records grid origins, seam ranges, cropped map bounds and source identities without raster bodies. NYC Office of Technology and Innovation aerials for 1924, 1951, 1996 and 2024 are joined and windowed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Attribution and acquisition](R1B_TILES.md) include the four service URLs. USGS 1947 Central Park 122894 and Brooklyn 123124 are each cropped in the original scan grid. Their underlying photography dates differ. The maps cannot be swiped with aerials as if they shared a scale.

| Scope | OTI originals | Aerial windows | USGS windows | Matched neighbor strips |
| --- | ---: | ---: | ---: | ---: |
| Charlotte Street | 256 | 64 | 1 | 96 |
| Eastern Parkway | 360 | 100 | 1 | 160 |
| Union Square | 168 | 48 | 1 | 68 |
| Astoria | 144 | 36 | 1 | 48 |
| Separate case | 8 | 4 | 1 | 0 |
| Total | 936 | 252 | 5 | 372 |

All [257 canvas readbacks](../../research/r1/sixth/native/windows.csv) matched independent Pillow decodes of the original tiles or TIFF regions exactly in RGB. Each 640 × 640 window advances 544 pixels, with 96 pixels of overlap. The audit checked every supported pixel and every overlap and retained dark margins as explicit padding. It keeps five opaque scan bands visible and marks them unsuitable for measurement. The visual pass examined contact sheets covering every window, the application layouts, all fixed camera pairs and selected enlarged views. Independent reviewers rechecked Bronx and Brooklyn positions, Manhattan and Queens windows and all camera comparison blocks. This is a bounded sample of historical sources. It leaves the full archive search, asset-by-asset reference review and human decisions open.

## Direct check of the built scene

An initial count exposed a gap. The 62 R1E views include 34 fixed plan frames. The 85 m Brooklyn view was captured only in 1924. The new paired run adds 1951 at both layouts and reruns the entire 9 widths × 2 layers × 2 layouts matrix. It overlaps the regression set. Counts must stay separate.

For each of the [36 observations](../../research/r1/sixth/native/camera.csv), reconstruct the native mosaic from the checked canvas windows. Start at the recorded WGS84 center. Compute the latitude and longitude of pixel centers using an azimuthal equidistant projection at the nominal width. Convert to XYZ 18 and sample with bilinear interpolation. The reference bypasses the app's projected texture and local projection matrix. No camera or displacement is fitted to improve the score.

Compare brightness in rows 28% through 76% of the screenshot canvas, clipping the upper bound, with the source boundary, damaged scan ranges plus a buffer and exact scene-background pixels excluded. Brightness correlation tests alignment of displayed texture detail. Mean absolute error uses values from 0 to 255. Both tests share an acquisition and cannot prove that a source places a street correctly.

| Area | Views | Pixel comparisons | Minimum same-year correlation | Maximum other year | Strongest 24 px shift | Worst mean error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Charlotte Street | 8 | 2,945,856 | .999018 | .150921 | .763108 | 1.965 |
| Eastern Parkway | 12 | 4,410,632 | .997674 | .045267 | .929395 | 2.508 |
| Union Square | 8 | 2,874,456 | .998614 | .348026 | .807067 | 1.812 |
| Astoria | 8 | 2,960,880 | .998448 | .068634 | .792182 | 1.943 |

All 36 comparisons favored the same year over the other year, a vertical flip and four signed shifts. The weakest separation was Brooklyn at 85 m in 1951 on desktop. The shifted result still scored .929395 against .999721 for the intended projection. A second reviewer independently decoded the earlier cache and reproduced the measurements. The original shift test wraps at edges. A stricter [common-support replay](R1F_ATLAS.md) removes wrap, masks seams in the controls and avoids selecting samples by rendered background. All 36 still favored the intended image. Only the central image region was scored.

The street tests tell a different story. Against new DCP intersection proxies, 1924 and 1951 RMSE values are 7.45 and 7.12 m in the Bronx, 7.77 and 8.25 m in Brooklyn. Even the modern diagnostic exceeds the context limit. In Manhattan and Queens only 25 of 80 midblock attempts were readable, nine with clearer edges. None of these are sealed independent ground checks. No fit, datum correction, inferred facade or automatic approval follows.

## Corrections and retests

| ID | Surface | Failure | Correction | Safeguard | Retest | Observed result | Reopen when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F01 | Graphics | Blank canvas still ready after context loss | Suspend drawing, cancel pending work and rebuild latest view after restoration | No stale selection or geometry | 12 flows | 15 recoveries and 22 paused observations passed | Graphics backend changes |
| F02 | Native reader | 390 px image collapsed and overview distorted | Reserve mobile field height and preserve overview aspect ratio | Retain full window | 20 layouts | Visible at all tested widths | Device zoom changes |
| F03 | Right image | Replacing right layer evicted left | Refresh recency of left layer | Bounded two-image cache | Five sequential changes plus mixed pixel check | Both sides match, late loads discarded | Cache or loading changes |
| F04 | Source navigation | Hash-only change left the previous site open | Reload on fragment changes | Preserve area and image year only | Five return trips, independent deep links | Passed | Routing changes |
| F05 | Small phone | Warning covered the entire Astoria selection at 150% | Reserve caption and toolbar rows up to 365 px | Preserve warning | Seven mobile flows | 0 to 215 visible selection pixels at 320 px. Partial 390 px occlusion remains | Caption or viewport changes |
| F06 | QA | Test used wrong Union Square row and treated local image blobs as external | Sample B2 from row 304 and allow only same-origin blobs | Reject corrupted bytes and outside requests | Repeated controls | Band boundaries and refusal passed | Source bounds change |
| F07 | Coverage | Two 1951 plan captures missing | Add paired option and recapture both years | Legacy matrix stays reproducible | 36 comparisons | All tested, zero historical approvals | Any projection change |

### Operational evidence

[Graphics and delivery](R1F_RESILIENCE.md) records all 54 workflows and 236 screenshot hashes. All 104 general, 38 focused, 62 plan and inventory, and 24 transition captures were replayed. Of these 228, 225 matched the previous images byte for byte. Three changes were confined to the desktop sidebar. There were 40 general texture checks, 62 projection checks and 136 date checks. Normal browser suites produced zero console or page errors. Deliberate network failures are recorded separately. Chromium used software graphics and emulated phones.

Rebuilding from the source caches reproduced both app trees, both standalone and paired scene builds and the native reader byte for byte. The compact tree uses 35,196,446 bytes. The full private tree excluding optional materials uses 69,167,924 bytes and exceeds the 45 MiB limit. The comparison materials remain outside the release distribution. Public Pages and R2 remain held. No Drive writes, outreach or release changes.

## Next work within R1

1. **Bronx**. Locate the vesting record, physical closure evidence and reopening or works acceptance. Test a 1977 street interpretation against dated photographs and contemporaneous public works plans. Treat a sewer easement separately.
2. **Brooklyn**. Locate the original field book and setting-out survey. Require independently dated ground references before using the Arch shadow or transferring height to a footprint. Challenge both Class C rail alignments with project and service dates.
3. **Manhattan and Queens**. Seek dated engineer surveys and ground-level corner records away from raised targets. Match facade returns separately from street axes. Keep contradictory dates and seven ambiguous intersections visible in the queue.
4. **All areas**. Predeclare 12 fit and eight withheld stable points for each area and date. Do not reuse exploratory readings. Retest the full app against new evidence, including all 306 modern geometry records, missing windows for metadata, disputed parcels, street furniture and three-dimensional studies. Preserve the 12 entrance holds.
5. **Review and release**. Resolve the remaining 390 px caption interference and small targets without reducing warning content. Verify physical phones, other browsers, interrupted graphics and the GPU and vault stages on real hardware. Finish all 48 camera families, independent review and the community process. Keep the [program gates](PROGRAM.md) intact before counting R1 or beginning R2.

[Reproduction guide](R1F_REPLAY.md)
