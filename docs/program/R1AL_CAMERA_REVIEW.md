# R1AL · Independent check of the two detailed pilots

**The changed controls clear the stale ground estimate. The first fixed build still sometimes shows the previous draw count.** Treat these as separate questions. Good mosaic identification at the elevated angle does not test every visible building.

## Frozen comparison

I used [the design](../../research/r1/thirtyeighth/design.json), the R1AK fixed build (index b6691ac7), and the R1AL fixed build (66453e83). I verified the eight previous result pins, nine R1AK build pins and 20 R1AL aerial pins. All 324 files under tilesets, terrain, maps and orthos share underlying files between these staged roots and the subsequent counter candidate. They are useful for a controlled software comparison, without independent source corroboration.

The R1AK control in QA/before retained 69,504 of 91,041 and “76.3%” across both a clock input and resize. The newly measured R1AL Brooklyn pages at noon and 13:00 respectively match the two corresponding measured control JPEGs byte for byte. The two intervening stale states now clear. Charlotte Street starts and remeasures at 97,054 of 112,696 (86.1%). Both pilots report empty text and no residual count attributes immediately after the input sequence and after resize from 1034 × 672 to 1172 × 746. I inspected these twelve screenshots and the recorded control states. The time setter receives day 116 again and the changed hour. This tests their combined event sequence. The shrink and expansion tests provide no standalone proof about a later asynchronous attachment.

## Ground area, frame identity and historical limits

I used independent Python calculations on the saved frames, without calling the project's scorer or re-running Chromium. The simulation is April 26, 2026 at 13:00 on the solar clock. Only the mosaic selection changes across the four elevated checks. The recorded view matrices give 74.000° and different azimuths from the earlier R1AK orbit. The old obstructed Brooklyn pose with 30.5% ground and a losing 1996 composite remains a distinct adverse case.

| Elevated scene | Button on 384 × 360 | Exact green on 664 × 622 | Eroded fixed projection |
|---|---:|---:|---:|
| Eastern Parkway | 103,242 / 138,240 (74.7%) | 307,711 / 413,008 (74.50%) | 11,951 / 15,222 (78.51%) |
| Charlotte Street | 125,371 / 138,240 (90.7%) | 373,602 / 413,008 (90.46%) | 11,899 / 13,245 (89.84%) |

The button counts exact magenta in a separate opaque, reduced-resolution two-pass test. At native resolution I counted exact RGB (0,255,0) in the tagged scene and checked the isolated photograph for backdrop RGB (13,28,39). The fixed test weights projected source positions. All rounded positions are distinct here. All three estimates exclude overlying HTML and measure different populations. A high camera can reduce the button fraction, as it does in Brooklyn. None of these estimates measures how much of a historical subject is legible.

I decoded the 129-square red and green height bytes, interpolated onto the 97-square vertex grid and applied the recorded terrain exaggeration to 0.14 times relative elevation plus the active Charlotte Gardens correction in the Bronx. This is a 2026 terrain assumption even under 1924 imagery. I projected alternating source centers 24.5 through 998.5 on each 1024 axis, using the mesh diagonal, recorded transforms and positive forward depth. Canvas coordinates satisfy 16 < x < 648 and 178 < y < 491 in pixel-center indexing. Interior requires the full 3 × 3 neighborhood within eight levels per channel of green. I compared bilinear luminance with each candidate, using each source's inverse registration where present. The flip and four ±20 shifts precede that transform. The margin compares normalized dot products after mean subtraction against all eight alternatives.

## Direct subject test

I projected the GLBs listed as attached at height, using the existing static array decoder and an independent double-sided pixel-center triangle test with reciprocal depth. The final column counts projected source positions whose nearest rounded pixel meets the subject first among the attached GLBs, before the eroded ground mask. It measures possible **obstruction** in that test.

| Subject | Projected y range in canvas edge coordinates | In-frame centers with subject first | Fixed samples on subject |
|---|---:|---:|---:|
| Library | −3.7 to 239.3 | 45,200 | 696 |
| Arch | 538.6 to 643.2 | 4,014 | 0 |
| P.S. 61 | −18.6 to 143.4 | 12,240 | 0 |
| 2010278 | 381.3 to 511.1 | 9,588 | 527 |
| 2010282 | 400.8 to 446.3 | 1,379 | 61 |

The canvas cuts off the bottom of the Arch and the top of the school. Even the whole fixed window misses both. The visible 2010282 mass extends to x 666.5 past the right edge. The projection excludes terrain occlusion, separate ornaments, material discards and GPU multisampling. Exact green intersects 46 predicted building center hits in Brooklyn and 97 in the Bronx. Preserve those disagreements. Mesh attachment, tag category and final visibility are different tests.

I also challenged the visibility estimate against the 1996 page captures. The dark date and inventory boxes overlie much of P.S. 61 and part of the Library. Taking interior box samples at canvas rows 14–98 and columns 14–313 or 361–647 in the Bronx, 14–380 or 398–647 in Brooklyn, gives 5,978 school hits and 17,168 Library hits under these samples. This is a manual conservative region test. It neither measures text opacity nor asserts that every covered pixel is unreadable. A dedicated building review should offer a clear framing with a margin around the entire subject and unobstructed labels.

## Mosaic challenge

| Pilot and layer | Ordinary | Strongest alternative | Ordinary interior | Aerial alone | Aerial interior |
|---|---:|---:|---:|---:|---:|
| BK 1951 | .49189 | .18367 | .97065 | .99784 | .99795 |
| BK 1924 | .69350 | .29843 | .97179 | .99425 | .99488 |
| BK 2024 | .27621 | .16886 | .94319 | .97957 | .97963 |
| BK 1996 | .31017 | .19504 | .94958 | .97619 | .97570 |
| BX 1951 | .81898 | .38206 | .97328 | .99842 | .99845 |
| BX 1924 | .75301 | .25183 | .97938 | .99697 | .99716 |
| BX 2024 | .71359 | .34311 | .94144 | .97248 | .97004 |
| BX 1996 | .73738 | .37335 | .94625 | .96561 | .96313 |

Both populations exceed 100 samples and 25% retained support in all eight elevated cases. All 32 selected comparisons beat the eight alternatives each. All 24 wrong-year declarations necessarily lose in the whole aerial-only test because their rival set contains the higher-scoring actual year. No isolated image had even one exact backdrop pixel. This corroborates the native denominator here. The two oldest layers have illustrative color in the ordinary scene. The ordinary and unmodified source agree far less closely in Brooklyn 2024 than an interior-only score suggests.

I reviewed all eight original 768 px PNGs, the ordinary, tag and isolated buffers for each date, and the check pages. Brooklyn shows the long pre-Library form against the pale 1924 wedge, curved light frontage in 1951, 1996 hatching and the darker triangle in 2024. The Bronx shows closely spaced historical rows, large bright street and schoolyard areas in 1951, later detached roof groups and a much more legible 2024 roof and courts. The ordinary school, Library, quarter-round Bronx building and neighboring roof masses remain fixed across image switches. The later Library and Bronx massing visibly obstruct early evidence. Treat the visible round cap in Brooklyn and [flat roof at 2010278](R1AC_PILOTS.md) as outstanding [model discrepancies](R1I_HEIGHT.md). The HUD distinguishes the mosaic from 2026 and warns that gaps do not establish vacancy. This comparison cannot verify a historic construction date, the status of an individual property, or a 1924 flight date from the selected layer name.

## Stability and budget

I verified all 40 canvas PNG and 44 page JPEG digests against QA/before, bk and bx reports respectively beginning 0fa897b3, 89d00e16 and 7bb865e5. All three drivers completed without recorded errors. Each ordinary PNG matched its repeat. Each pilot kept one tag digest over all dates. I inspected the low, rapid, redraw and high pages. Each low camera and its two controls agree on every event field including the PNG digest. The high returns match the respective previous high 1996 PNGs, camera and inventory. The Bronx event matches all fields. Brooklyn differs only in stats.

| Pilot and pose | Loaded / eligible / attached | Tagged building submissions over three frames | Reported calls |
|---|---:|---:|---:|
| Brooklyn elevated | 51 / 47 / 18 | 198 | 71 initially, **175 on return** |
| Brooklyn lower | 51 / 47 / 46 | 510 | 175 |
| Bronx elevated | 40 / 36 / 20 | 183 | 66 |
| Bronx lower | 40 / 36 / 26 | 252 | 91 |

These aggregate building submissions span three frame requests. For example 510 gives a mean of 170 per frame. Ground contributes one additional instrumented draw per frame. Other draw families and offscreen passes are outside those counts. Isolated inspection has zero building submissions and one ground draw per frame in every case, yet the stored HUD field retains 71 calls in Brooklyn for 1951, 2024 and 1996 and 66 in the Bronx for 1924 and 2024. The three remaining isolated cases report one. The HUD stats chip is hidden in inspection. The Brooklyn high return exposes the same lag in the ordinary view.

**Six stale counter samples in 40 events.** The initial version updated every twentieth frame or on filter changes. All stored readings sit below 250, but these readings cannot certify the exact per-frame peak. The subsequent counter code publishes after rendering when calls, triangles or loaded size change, and invalidates on date filtering. The source strip accumulates its second pass. This is a source inspection of the correction, without a runtime sign-off on the later candidate. Compare synchronized totals, layer, attachment and frame hashes together. For a peak budget enforce the bound on each sampled frame, with the scope of offscreen passes stated separately.

No conclusion here covers missing-pier recovery, historical acceptance, other viewports or public release.
## Final counter review · separate short trials

I checked the subsequent counter build f268abb9 against the matching ten states per pilot in the fixed runs. These controls skip the resize, measurement clicks and rapid-toggle sequence. I used independent local code to compare the PNG and page digests, camera, applied uniforms, attached inventory, submission counts and HUD reports. I inspected the probe expansion. It counts WebGL 2 drawElements, drawArrays and their instanced variants on the viewport's default framebuffer over three animation-frame requests. A count divisible by three and matching three times the reported value corroborates the mean. It cannot bound each frame individually. This excludes offscreen work, including the two visibility passes.

**Brooklyn** (meter-bk report 5b4e4461) recorded 213 calls across three requests at each elevated ordinary date and on returning high. These comprise 198 building, three terrain and twelve other submissions. The HUD now reads **71** in every high view, including the former 175-call return error. Each isolated view records three terrain calls, no buildings and a stored value of one. The low control gives 525 calls including 510 building and three terrain, or 175 per request. All ten PNGs are byte-identical to their fixed counterparts. The page screenshots differ, with the sidebar now at the clock and different inventory text.

The shorter Brooklyn run carries 50 loaded and 46 eligible. Only 3029360 drops out of those sets relative to the earlier run. It belonged to neither earlier attachment set. Projecting its entire GLB gives forward depths above 271 m and rightmost x −18.76 low and −62.64 high, outside the left edge. The changed cache history is consistent with omitting the resize. The experiment did not isolate the cause. The attached sets still agree, 46 low and 18 high.

The ten Brooklyn pages show the same underlying imagery and model visibility limits. At low the full Arch fits at x 398–526, y 383–540, and the Library is clear of the upper panels. I repeated the double-sided triangle test on the matching lower canvas. The Arch has 13,440 first-hit centers and Library 19,576. The return to high crops the Arch and covers much of the Library again. Even perfect draw accounting cannot improve that framing.

**Bronx** (meter-bx report 009ad733) recorded 198 calls over three requests at each elevated ordinary date and on returning high. This comprises 183 building, three terrain and twelve other submissions, with the HUD at **66**. At low the count is 273 over three requests with 252 building, three terrain and eighteen others, or **91** per request. Every isolated state records exactly three terrain calls with the stored counter at one. All ten PNGs match their earlier counterparts. Like Brooklyn the surrounding page differs.

Charlotte Street carries 33 loaded and 29 eligible. Seven earlier loaded and eligible records are absent in the short trial (2010286, 2109862, 2126639, 2010302, 2010304, 2010526 and 2010528). The 20 high and 26 low attachments are unchanged. The minimum projected x among those seven omitted GLBs is 678.7 low and 672.9 high. Every vertex has positive camera depth. Neither view would contain them on this 664 px canvas.

I inspected all ten Bronx pages. The aerial-only views expose the historical street and roof contrasts underneath the repeated current school and ranch forms. At low P.S. 61 and 2010278 fit below the date and inventory boxes. The lower triangle test gives 7,518 and 12,501 first-hit centers respectively. Only a sliver of 2010282 remains on the right at x 644–706. Of its 435 in-frame first-hit centers, 311 fall in the rightmost twelve columns. The high return shows more of this model but again mostly hides the school behind the top panels.

**Result for the two short trials.** All 20 main-frame totals equal three times their corresponding stored count. This resolves the six stale readings on these controls. Each of the 20 PNGs and 20 JPEGs matches its own recorded digest, both reports completed without logged errors and all 20 canvases match the earlier fixed run. The check concerns the short counter sequences only. It does not establish a per-frame maximum, a complete GPU budget, a historical model match or clearance for release.
