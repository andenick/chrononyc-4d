# R1AH · Read the archive beside the four-area viewer

**Round 1 is open. Zero rounds accepted.** The same 12 references now open from both the 3D viewer and a smaller standalone plan atlas. The register contains 440 observations. A reference provides something to check. All 480 questions remain open, including 237 without a registered reference.

[Private launch and replay](R1AH_REPLAY.md) · [Design](../../research/r1/thirtyfourth/design.json) · [Verification](../../research/r1/thirtyfourth/verification.json) · [Next tests](../../research/r1/thirtyfourth/replan.json)

## What changed in the evidence

|Area and source report|Questions with a reference / 120|Notes|Notes with locators|Citations|Decision|
|---|---:|---:|---:|---:|---|
|[Charlotte Street](R1AH_PILOTS.md)|48|89|14|16|The mortgage confirms the predicted 151 ft 10 in and the $75,000 loan. No address on this entry. Do not merge 1500 and 1510.|
|[Eastern Parkway](R1AH_PILOTS.md)|57|88|17|17|An engineer describes 200 ft Flatbush curves and raised outer rails. Neither the alignment along the Parkway nor the Arch shadow has independent control.|
|[Union Square](R1AH_MANHATTAN.md)|85|146|35|41|Lincoln is southwest in the 1929 account. The proposed arrangement fails comparison with the guide and later placement. Retain both unknown transfer dates.|
|[33rd at 31st](R1AH_QUEENS.md)|53|117|28|28|The paving sequence has stronger support. The 150 ft apartment reference fits incompatible sides of the next street. Keep 33-02 withheld in 1924.|

Three parallel reviewers added 36 observations and 40 citations. Three more questions now have a reference. Including the 25 older-note citations added here, 94 observations have 102 locators. The remaining 346 still depend on report names. The Queens northern width now links to its 15 individual stations. The Manhattan comparison identifies the role of the guide separately from the two photographs. The new source work includes factual readings of archive items that are excluded from distribution. No new copyrighted clipping is embedded.

The four areas retain 2,101 records, 44 holds and 48 open camera families. A 1924 background and 2026 models can coexist on purpose. This directly exposes temporal disagreement. The default 3D scene cannot certify what stood in 1924. No geometry or time interval was approved.

## Inspection, correction and rerender

1. Checked the preceding handoff and rebuilt its 60 controls including 18 failures. Pinned the new tests at `dec369f`. The compact viewer now requests the area's catalog and first source only on opening the archive. A digest failure leaves the map usable and offers a retry.
2. The first 64-screen run missed a visible overlap in the 2D reader. The next 92 captures added a vertical check. Two reviewers checked those screens against all 12 inputs. They found clipped lines, missing corners, a diagram centered on 33-04, hidden notes, unrelated search matches and a missing locator. Two partial runs retained 30 and 33 frames. One test waited on a closed dialog. The other exposed a false match for “gate house” across unrelated words.
3. Rerendered with fitted text, an overview of both statues, a corrected Queens focus, note-level phrase search, position fixes and links back from specific citations. Both reviewers inspected the 110 final archive screens and 104 first complete atlas views. “Gate house” now returns one observation and “1510” six. “Mounted” still finds Homer as well as Washington. Use the actual citation to identify the subject.
4. The standalone atlas originally had a broken help selector. Kept that failed frame. After review, the Brooklyn trolley paragraph still clipped horizontally when enlarged. Added fit and larger type and reran all 104 views. Only the two trolley zoom JPEGs changed. Both were visually rechecked. The Queens paving row still needs panning on phones. Fitted captions can be small, and a narrow Bronx reader crop starts partway through a heading.
5. The managed browser denied direct file navigation. The atlas passed on loopback with networking disabled after load. All 12 reference-to-note-to-reference paths returned the exact observations and image at 1280 and 320 CSS pixels. A corrupt catalog was rejected in all four 3D scenes. Each retry and archive close preserved its camera. The final runs have no console or page errors. These are desktop Chromium tests including emulated narrow widths.
6. All [20 plan comparisons](../../research/r1/thirtyfourth/map-diff.csv) preserve prior state, text and every decoded channel in x 0–919, y 80–839. All 312 decoded atlas inputs match the expected files. [168 visible regions](../../research/r1/thirtyfourth/display.csv) across 56 nonmodal screens have minimum grayscale correlations .99594 left, .99285 right and .94547 for the reference. This checks display against pinned bytes. It says nothing about the accuracy of a missing building. Dialogs were inspected separately.

## Brooklyn · what changes the inferred year?

At simulated noon on 14 February 2026, Central Park reports 51 mm. Keep the sun and camera unchanged. Inject snow only in the diagnostic harness. Compare against a flip, four shifts and three other years with strict superiority, more than 100 samples and at least 25% retained. A 3 by 3 tag neighborhood defines interior terrain. Keep repeats and identical sets in the decision ledger.

|Cover|1996 minus 1951, full region|Same contrast, interior|
|---:|---:|---:|
|0|+.09442|+.71297|
|.2125|+.01553|+.60302|
|.425 observed input|−.05250|+.39350|
|.7125|−.12270|+.02802|
|1|−.16599|−.23833|

[Six of 56 checks failed](../../research/r1/thirtyfourth/light.csv), all on 1996. At .425 the image alone scores .94278. The whole scene scores .07663 against .12913 for 1951. Bright buildings remain prominent while markings disappear. The repeat and common terrain add two duplicate failures. All 1951 controls pass in two poses. Four prior native buffers match byte for byte. A reviewer repeated the comparison on 56,537 unique pixel centers. The sign still reversed. Ground-only changes agreed with the isolated source difference at r=.9684.

The follow-up was frozen at `3f836e2` **after seeing the first results**. The previously reserved pose is spent. [Five of 24 checks failed](../../research/r1/thirtyfourth/results.json), all whole-region 1996 including a repeat. Per-draw snow readback covered both surfaces. At that pose 2024 wins without snow by .03585 and with model snow alone by .02058. Terrain snow alone makes 1951 win by .01212, increasing to .05167 with both. All five comparable 1951 buffers repeat exactly. The reviewer replayed the scores and inspected 14 buffers and eight page captures. Their exploratory split found that differences in mean brightness between surface classes outweighed the lead within classes. Recheck that independently before using it. Guided 1951 color differs from the isolated grayscale inspection. There is no demonstrated texture swap or historical snow measurement here.

## Boundaries

Research 22/22, Wave 6 5/5 plus 11/11 and policy 279 tiles, five protected, zero violations. Tests went from 359 to 370 passing with one dependency warning. Active 14.68 MB, total 19.01 MB for the policy tile budget. The private viewer is 53,708,472 bytes and the standalone atlas is 15,129,139. The separate default pilot still exceeds its delivery budget. No physical-device tests, GPU vault execution, independent historical acceptance or community authorization. Release held, no Drive transfer, push or outreach.
