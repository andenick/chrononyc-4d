# R1AJ · How can we tell which year we are looking at?

**R1 remains open. Zero of six rounds accepted.** This is the thirty-sixth investigation inside R1. The old detailed viewer could silently label 2024 pixels as 1996. The new one rejects substituted images in both pilots. A separate experiment shows why correctly labeled images still cannot validate historical geometry in a heavily obstructed view.

[Private viewing and replay](R1AJ_REPLAY.md) · [Design before testing](../../research/r1/thirtysixth/design.json) · [Capture receipts](../../research/r1/thirtysixth/verification.json) · [Next investigation](../../research/r1/thirtysixth/replan.json)

## What each observation supports

Choose **Historical coverage** in the offline atlas, then a scope and an axis. Each cell counts matching questions once. Open it to see only the observations in that category. In the four-area viewer choose **View archive → 120 questions**. Search includes the reason for each classification. A location can have records in several categories. A site reference could apply to an intersection, a named neighbor or an administrative entry. Check the limit and next check before connecting it to a parcel.

| Area | Referenced out of 120 | Notes | Site | District | Proposal | Rejected | Unresolved | Notes with locators | Citations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Charlotte Street](R1AJ_PILOTS.md) | 57 | 106 | 63 | 20 | 8 | 9 | 6 | 40 | 43 |
| [Eastern Parkway](R1AJ_PILOTS.md) | 71 | 112 | 82 | 5 | 11 | 7 | 7 | 60 | 66 |
| [Union Square](R1AJ_MANHATTAN.md) | 93 | 178 | 118 | 13 | 24 | 11 | 12 | 101 | 118 |
| [Astoria](R1AJ_QUEENS.md) | 66 | 143 | 77 | 36 | 8 | 7 | 15 | 87 | 104 |
| Total | 287 | 539 | 340 | 74 | 51 | 34 | 40 | 288 | 331 |

The teams added 36 observations with 51 citations and 35 further links to earlier notes. Of 480 open questions, 193 have no reference. Of 539 notes, 251 still rely on named reports alone. Exact matches require both question ID and observation text. Generation rejects missing, extra, ambiguous or misfiled decisions. Tests cover all 1,408 coverage cells across both axes, eight filter states, four places and two widths. Earlier context flags remain in the records. The individually reviewed scopes take precedence in this edition.

- The 1990 school-day play sign at Crotona Park East cannot establish reopening south of Boston Road. Deed indexes distinguish lots 17, 23 and 32. The street frontage and Boston Road track alignment remain open.
- The Brooklyn accounts do not resolve the track centerline or exposure time of the Arch shadow.
- Union Square’s conditional cession, farm purchase and awards for neighboring structures describe different transactions. The reported projection would occupy less than half a narrow map stroke. No boundary or monument move follows.
- The DOT photograph and inspection records favor the northeast Astoria corner. Weekdays agree in 266 of 272 grouped allegations. The sign-coordinate test failed. Keep 33-02 held in 1924. [Independent check of both expansion areas](R1AJ_MN_QN_REVIEW.md).

## One caption failed review

The 1893 *Eagle and Brooklyn* illustration is the fourteenth reference in the viewer. The first caption mistakenly placed shafts at the centers of two decorated panels on each pier. [Independent enlargement](R1AJ_BK_BX_REVIEW.md) of the Eagle scan and the upright 1894 Parks view showed three apparent shafts enclosing those two bays. The conspicuous freestanding foreground columns in the Parks plate are separate. The first marks and failed caption remain in the audit history. We corrected the note, both linked citations, classification key and caption, rebuilt the archive and atlas and repeated the browser run.

No exact exposure date is known. The measured clear fraction of 212/523 in the print agrees with an independent reading of 212/525 within broad edge uncertainty. At the straight wall the frontal model gives 132/296 on desktop and 54/124 on the narrow canvas. Measuring the projecting base can produce a misleadingly close match. No rescaling. In the app the early crown is plain, the later crown schematic, and only one strong vertical relief per flank survives. Shaft and medallion detail remain missing. All 90 diagnostic rows repeated with either reference displayed, including 30 rejected at the high threshold. [Measurements](../../research/r1/thirtysixth/facade-results.json).

## Dated aerials in the detailed pilots

The [fault experiment](../../scripts/qa_r1aj_identity.py) offers a valid 2024 KTX2 and fallback PNG under the 1996 filenames. Both old scenes showed ready 1996 with exactly the 2024 canvas hash. The initial harness incorrectly expected a second network request even when the first texture was accepted. The first log records that failed assertion. The corrected reproduction required only the observed KTX2 interception and identical rendered pixels. No source file changed.

Commit `4022d2a` pins [20 shipped textures](../../viewer/src/scene/aerialPins.json) across two pilots and four years. The loader checks the channel path before looking up an isolated cache, hashes downloaded bytes before passing the same bytes to the decoder and checks the color tier. If either compressed channel fails, it uses only a verified unaligned PNG. If that also fails, it clears the image year, displays an error and allows same-button retry. Web Crypto requires a secure context such as loopback. These checks cannot certify the original flight date, spatial alignment, registration metadata or independent maps in other readers.

Both pilots passed all four new cases. Double substitution blanks the plane and a clean retry restores a distinct 1996 image. Compressed-only substitution, swapping the 1924 illustrative channel and redirecting the 1996 manifest pair to 2024 select verified fallback. No browser errors. [Independent review](R1AJ_IDENTITY_REVIEW.md) found a blind feature matcher chose correctly in only five of eight distinct cases. Projecting the known camera is a separate follow-up.

## Summer orbit failed the acceptance test

The fixed July 7, 2026 noon simulation uses Central Park weather, 0.5 mm precipitation, zero snow and a wetness uniform of 0.1. The four aerials use a single new camera, inventory and identical surface tags. A brick facade and projecting ledge hide much of Grand Army Plaza. The test compares brightness against the projected image, a vertical flip, four shifts and three other dates. All ordinary frames repeated byte for byte.

| Aerial | Isolated correlation | Ordinary correlation | Strongest ordinary rival | Ordinary lead |
|---|---:|---:|---|---:|
| 1924 | 0.93904 | −0.10174 | 1951 | −0.12976 |
| 1951 | 0.92824 | 0.16356 | South shift | +0.04238 |
| 1996 | 0.88433 | 0.00316 | 1951 | −0.10979 |
| 2024 | 0.88785 | −0.06661 | 1951 | −0.16541 |

All four isolated images led, and all 12 wrong-date declarations failed as intended. Nine of 20 whole-region positive cases failed, including the repeats. Suppressing the intercepted building draws restores all four leads but leaves dark fragments near the horizon. The diagnostic does not isolate every model. Only 6,737 of 63,129 samples are inside visible ground after a 3×3 erosion. The 10.67% share fails the predeclared 25% floor in all 20 interior tests. **29 of 52 outcomes missed expectations.** No recrop, lowered floor or historical acceptance. [Decisions including negatives](../../research/r1/thirtysixth/scores.csv).

## Evidence and release

The initial four gates passed with 376 tests. After changes, research 22/22, Wave 6 5/5 plus 11/11, policy 279/279 and 5/5 locked with zero violations, pytest 386 passed with one dependency warning. Active and total budgets remain 14.68 MB and 19.01 MB. TypeScript and Vite passed with a large chunk warning on the detailed build. Corrected four-area QA covers 354 images. Another 60 cover the corrected detailed build, including the failed summer comparisons. There are 772 capture receipts across all attempts. Automated receipts and selected visual comparisons do not establish exhaustive review of all outputs.

The 20 map regions and states were unchanged against R1AI. The atlas matched 348 source inputs and [180 visible regions](../../research/r1/thirtysixth/display.csv). Lowest correlation by region was 0.99594 left, 0.99285 right and 0.94547 reference. The 16 [Queens strips](../../research/r1/thirtysixth/strips.csv) scored at least 0.98431. All 28 source routes returned. Narrow enlargements require panning and some Queens text requires Fit page. Chromium widths simulate screens. Physical devices remain untested.

The 2,101 records, 44 holds and 48 open camera families carry forward. No historical approvals. Keep rights, community, hardware, cold vault and physical-device gates open. No external publication, outreach, Drive upload or push. Public Pages and R2 remain held.
