# R1E · Reading selected records on a phone

Private mobile simulation for [D13](R1D_EXECUTION.md). This check concerns which words and controls a reviewer can see and reach. It does not verify historical placement, source interpretation or eligibility for release.

## Verified result

The [final private replay](../../research/r1/fifth/mobile/final.json) passed all seven flows with no console or page errors. The study, map and search actions focused the selected record and exposed its first two text fragments on **18/18** checks. The inventory selector remained visible on all seven entries. Selecting a different inventory item or restoring the example focused the explanatory note and showed its opening lines on **14/14** checks.

### Astoria at 33rd Street and 31st Avenue

Y positions below are in CSS pixels from the viewport top after touching the 1924 study. The first row of the record starts below the date controls. The viewport can show only part of a longer note at once.

| Viewport | Text | R1D record top | Final date strip bottom | Final record top | Final first text | Fragments visible initially |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 390 × 844 | 100% | 862.2 | 457.1 | 467.2 | 478.2 | 9/9 |
| 320 × 568 | 100% | 676.5 | 324.6 | 334.5 | 345.5 | 10/10 |
| 390 × 844 | 150% | 970.9 | 460.5 | 470.3 | 481.3 | 11/11 |
| 320 × 568 | 150% | 854.9 | 328.0 | 338.3 | 349.3 | 7/16 |

All 86 measured fragments across the seven primary records could be read by scrolling. The tester requested first-line positions 8.5 and 0.5 pixels below the sticky boundary, then 7.5 pixels above it. Actual offsets vary slightly as scroll positions are rounded. **A manually scrolled line can still cross the sticky edge** in all seven layouts. The fix positions a fresh selection below the controls and leaves manual scrolling available. The test checks beginning, middle and end together to establish reachability.

The mobile replay includes 83 private viewport screenshots. At 320 pixels with 150% text the Astoria 1947 map retained its warning about street offsets and highlighted Map. The two-line Brooklyn milestone row kept the five individual years intact. All 15 fixed-scale buttons selected the requested width. A change to 1951 preserved the last selected width in each layout. This checks the interface and the reported camera setting. It does not independently calibrate the camera against a surveyed distance.

At 320 pixels with 150% text, the earlier closed selector clipped the end of “Modern records · single outline”. The final screenshot shows “Modern records” in full. The automated overflow check covers navigation, toolbars, date buttons, paired controls and captions. Native picker popups and their truncation behavior need physical device review.

## What failed

On the [R1D package](../../research/r1/fifth/mobile/r1d.json), touching the 1924 study for BIN 4008898 in Astoria changed the model filter and map. At 390 × 844 the selected record started at y862.2, below the display. At 320 × 568 it started at y676.5. The same issue affected the other tested studies. Across seven selections no study exposed its first two lines, and none of the four Astoria map actions did. A person could scroll to the record, but the active element did not identify it.

In the [first revision](../../research/r1/fifth/mobile/first.json) the selected record received focus with its first two lines visible. All five Brooklyn milestone labels then wrapped within the year at 320 pixels with larger text. The 1898 button visibly read “189” above “8”. The milestone row needed enough room for four digits per button.

The [first inventory build](../../research/r1/fifth/mobile/inventory-initial.json) kept the five dates intact, but showed a new problem. After the Astoria map, changing to modern records hid the focused layer selector in all four layouts. At 320 × 568 with enlarged text it sat at y251–308 beneath the sticky map and year controls ending at y328. Selecting alley record `inkn-q76z-106988-0` placed its first text at y553.9. No complete line was visible. Across all layouts only one of seven alternative selections and one of seven example resets showed the first two lines. The initial driver failed six flows on the note test. Reviewing the screenshots and focus bounds exposed the additional layer issue, now separately asserted.

## Defect and decision log

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E-M1 | Study | Activated control and record outside reading area | Move focus after the requested view is ready | Preserve chosen record and date | D13 | R1E | First two lines hit-test on 7 studies and 4 map actions |
| E-M2 | Search | Selection stayed in dropdown | Focus selected observation, allow exit by keyboard | BIN preserved | D13 | R1E | 7/7 selections focused, both initial lines exposed |
| E-M3 | Text | Narrow navigation overflow and split years | Wrap labels and move whole years to a new row | Preserve full year | Mobile | R1E | Zero measured horizontal overflow or split year buttons |
| E-M4 | Reading | Long records exceed visible space | Allow ordinary scrolling, maintain reachable beginning and end | Keep date context | D13 | R1E | All study line fragments reachable across three stops |
| E-M5 | Keyboard | Focus can fall under the date strip | Recheck after layout changes | No keyboard trap | Mobile | R1E | Four reverse paths through native date fields return to the layer selector |
| E-M6 | Inventory | Entry selector and selected notes hidden | Keep entry focus visible and reveal explicit results | Modern context only | Modern records | R1E | 7 entries, 7 alternate records and 7 example resets readable |
| E-M7 | Plans | Mode change alters page height | Keep the scale button in view and the plan locked on date switch | No historical acceptance | Fixed scale | R1E | 15 buttons select their requested width, 7 date changes retain it |

## How to replay

Use the [driver](../../scripts/qa_r1e_mobile.py) with a private static build and an unused directory outside the checkout and build. For the older package use the baseline command. The optional inventory switch requires a build with the new controls.

```sh
.venv/bin/python scripts/qa_r1e_mobile.py "$R1D_PACK" "$CAPTURES/before" --baseline
.venv/bin/python scripts/qa_r1e_mobile.py "$R1E_PACK" "$CAPTURES/final" --inventory
```

The baseline command records failed checks without failing the process. For targeted diagnosis add `--area astoria_33_31`. Early receipts preserve the driver state when the failure occurred. Later revisions added a middle scroll sample, an entry-focus assertion and a date change with a fixed plan.

The driver uses a new offline Chromium context at DPR 2 for every flow. It intercepts a reserved invalid HTTPS hostname with local files, blocks service workers and never requests remote imagery. The Astoria matrix crosses 320 × 568 and 390 × 844 with 100% and 150% text. Charlotte Street, Eastern Parkway and Union Square use the narrower enlarged condition. Pixel font declarations in the page stylesheet, including the nonempty record rule, are scaled once. Record text measures 13 and 19.5 CSS pixels. The test uses touch activation, Tab, Shift+Tab and direct Playwright select changes. It does not operate a native phone picker, software keyboard, screen reader or OS text-size preference.

Each capture stores CSS-pixel bounds as left, top, right and bottom. `bits` encodes text fragments in reading order. A 1 requires the entire fragment rectangle inside the viewport and top, middle and bottom samples hitting the record through `elementFromPoint`. A long record can have `focus_visible=false` because its entire box cannot fit. For such regions the check uses actual focus plus the first two text fragments. Ordinary controls must be entirely visible. PNGs stay in private scratch and the receipts retain filenames and SHA-256 digests.
