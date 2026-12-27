# R1AO · Where a page can take us

**R1 remains open. No round accepted.** Start with the private **Pages** reader to compare the 30 new observations with the app. The **Atlas** carries the full question register. These are two different studies. The 1924 image and the mixed-year overlays cannot place an eighteenth-century feature. Dates on the camera tests are viewer settings.

## What changed

The starting commit was `8bd4a3db6e61b559d681f25461f65a3c44c8b360`. Recovered all 1,567 R1AN screenshots and five build trees and repeated the selection discrepancy before editing. The [design](../../research/r1/fortyfirst/design.json) and the three regional designs precede the corresponding changes. The first catalog assembly waited on missing reports and then encountered an occupied output directory. The successful builds used fresh destinations. A missing display comparison folder was created before repeating that check.

| Area | New notes | Questions with notes out of 120 | Notes with direct references out of all notes | Links | Independent check |
|---|---:|---:|---:|---:|---|
| [Charlotte Street](R1AO_PILOTS.md) | 5 | 67 | 90 / 126 | 124 | [Two distinct crossings, one recollection](R1AO_REVIEW_PILOTS.md) |
| [Eastern Parkway](R1AO_PILOTS.md) | 7 | 82 | 101 / 137 | 135 | [Pass names and an aerial defect](R1AO_REVIEW_PILOTS.md) |
| [Union Square](R1AO_MANHATTAN.md) | 9 | 97 | 188 / 223 | 262 | [A rival crossing](R1AO_REVIEW_MN.md) |
| [Astoria, 33rd Street at 31st Avenue](R1AO_QUEENS.md) | 9 | 87 | 187 / 199 | 241 | [Ferry proceedings](R1AO_REVIEW_QN.md) |

The denominator stays at 480. There are 333 questions with at least one note and 147 without. Of 685 notes, 566 have direct citations and 119 still point only to reports. There are 762 links, including repeat witnesses and repeated pages. The supplement adds 53 links to 30 distinct scans in this set. A previously studied Perris plate is counted in that set. Fourteen observations provide district context, nine reject matches, three concern site evidence, two describe proposals and two are unresolved. None authorizes a placement or date.

The [early queue](../../research/r1/fortyfirst/priorities.csv) retains the wording of all 102 earlier blanks. Eighteen of 44 evidence leads gained a note, as did one reframed Manhattan question. That leaves 26 evidence leads, 31 reframings and 26 authority cases without notes. Through 1810 the inventory is now 61 of 144 with notes. The other newly referenced question concerns the later Astoria building comparison. The review covered only the named materials. It does not establish collection completeness or grant community authority.

### Changes after cross-review

* Read Young as **within a mile by two in the morning**. The publications repeat one witness. Reject use as an assault timestamp or lighting control. Keep Valley Grove and Flatbush pass names distinct without a map tie.
* A bright horizontal stripe in Brooklyn’s 1924 view is already present near input row 913. Exclude it from road and shadow controls. The current image is preserved.
* Bromley repeats 870 and 871 across Irving Place. Use the hotel, bank, diagonal and crossing together when reading the map. The approximate agreement at division 6 cannot register either map. Washington remains withheld.
* The Queens proceeding is identified by Archive leaf 37, 5 October 1801, immediately above [279]. The printed numeral is indistinct. The craft rule cannot count boats in service. Lease terms cannot place a landing at the study corner.

The reader offers 1924 imagery with 1924 records and 1924, 1951, 1996 and 2024 imagery with 2026 records. A generation number prevents a slower verification from replacing a newer selection. Map and page bytes must pass SHA-256 and decode before display. Two pages with language about enslavement require an explicit choice. The first build contained the notice helper but failed to call it. The 320-pixel keyboard test stopped there. The rebuilt reader passed three occurrences per width, including the repeated source. Browser checks covered every citation at 320 and 1280, rapid map changes, zoom and keyboard return. A notice gates display, not access to the bytes of a downloaded file.

## Selection, framing and ground

The detailed pilot labels the selected UID separately from the camera and offers **Clear selection**. Both the new control and temporal withholding clear the inspector and material selection. After clearing, focus returns to the active request if available, otherwise the first enabled subject or the year control. In the Charlotte Street example this puts focus on the school after leaving the house view. It does not move the camera.

* With records set to 2026, day 116, hour 13 and the 1996 image, frame BIN 2010282. At 1034 × 672 the click at 13% across and 45% down the canvas selects **2010281**. Previous view preserves that choice. The baseline and selected return matched their respective R1AN PNG hashes. Clearing removed exactly 1,300 changed pixels and restored the baseline hash, camera and attached IDs.
* The first scoring pass encountered adjacent label text in the captured inspector string. The scorer splits at the documented Category field and the probe now reads rendered text. A separate run without shader instrumentation read the UID from the adjacent value element directly. Maximum channel difference was 150 with selection and zero after clearing in the sampled region below the HUD and above the legend.
* Withhold at 1901, 1920 and 1985 respectively, resize to 390 while held and advance one year. Each automatic fit exactly matched the explicit fit. At 1900 focus returned to the year slider. A seven-step orbit and resize to 320 produced 103 changing intervals in 104 samples for every model. Small residual movement remained at the last samples. A subsequent return exactly matched each starting image despite resident cache changes. Peak sampled submissions to the visible framebuffer were 223. This is a limited software-rendered test.
* The first diagnostic vertex shader failed on both pilots because the added declaration preceded the version directive. The corrected hook inserts at the terrain uniform declaration. Both failures remain in QA. Perturbing only ground elevation in the diagnostic pass produced the following lower-tenth counts with a fixed camera, target and tile inventory.

| Opposite view | Interior pixels | Ground at −0.25 m | As built | Ground at +0.25 m |
|---|---:|---:|---:|---:|
| Arch | 1,723 | 0 | 0 | 0 |
| P.S. 61 | 1,338 | 0 | 45 | 147 |
| BIN 2010282 | 928 | 0 | 113 | 368 |

These are pixels occupied by terrain within the eroded isolated subject. The perturbation is synthetic. The results show sensitivity, without measuring real ground or authorizing a shift. A separately surveyed terrain surface, façade evidence and timed Arch shadow control are still needed.

## What the verification covers

[Receipts](../../research/r1/fortyfirst/verification.json) reconcile 801 original captures. The final 514 consist of 272 compact checks, 152 reader checks, 87 instrumented pilot frames or pages and three plain captures. The remaining 287 preserve the first compact build, interrupted reader and rejected shader trials. All final browser reports recorded zero console or page errors. Both compact builds matched the 20 prior area JPEGs. The final sample included 366 display inputs and 186 visible samples. Visual inspection included the source reviews above, regional plans, the four oblique comparison views, the held and reopened phone sequences, selected and cleared states, terrain masks, notices and reader examples. Hash and display checks do not substitute for item-by-item historical review. The full family and instance matrix remains open.

Research 22/22, Wave 6 5/5 and 11/11, policy 279/279 and 5 protected with zero violations. The test suite advanced from 412 to 420 passing with one dependency deprecation warning. TypeScript and Vite passed with a large-chunk warning. Only the index and four catalogs changed in the compact tree. Four pilot files changed. The public deployment hold, blocked models, material locks, date holds and protected paths are unchanged. No outreach or Drive uploads. No GPU, vault execution or physical-device testing was claimed.

[Replay](R1AO_REPLAY.md) · [Next checks](../../research/r1/fortyfirst/replan.json)
