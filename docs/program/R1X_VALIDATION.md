# Independent identity and date audit · R1X

**All 2,101 source entries reconcile. Forty-four comparison entries have no eligible day in the revised ordinary view.** The counts describe records. A property can have multiple footprints, multiple historical alternatives, or no usable historical representation. C02 and C03 remain open for historical acceptance.

I froze the [checks](../../research/r1/twentyfourth/verification/design.json) before inspecting results. Inputs were the R1W private full and compact folders and the repository at `3a43dfa`. I replayed the revised TypeScript first against the same frozen input to isolate logic changes, then against the final R1X full and compact folders. All pinned inputs except the two HTML entry points stayed identical between those two revised runs. No browser ran in this lane. No new aerial, entrance payload or application bundle is included.

## C02 · Follow the keys

| Source population | Original | Main | Separate | Other modern geometry | Metadata only | Terms hold |
|---|---:|---:|---:|---:|---:|---:|
| Charlotte Street | 597 | 183 | 0 | 38 | 376 | 0 |
| Eastern Parkway | 197 | 95 | 1 | 85 | 16 | 0 |
| Union Square | 467 | 313 | 0 | 142 | 0 | 12 |
| 33rd Street and 31st Avenue | 840 | 799 | 0 | 41 | 0 | 0 |
| **All** | **2,101** | **1,390** | **1** | **306** | **392** | **12** |

The [original crosswalk](../../research/r1/twentyfourth/verification/results.csv) and [revised crosswalk](../../research/r1/twentyfourth/verification/revised.csv) show both source and comparison IDs and inclusive eligibility intervals. Use area plus record UID to join. The 12 terms-hold slots are anonymous accounting positions, unsuitable for joins. I checked their actual IDs against the scene in memory. They do not occur in that payload. The pilot population begins with dossiers, including eight curated records. The raw library footprint UID outside those dossiers gives way to the curated Central Library. It is not an additional record. The [earlier inventory](R1E_EXECUTION.md) explains the separate roles.

The five full and compact scene pairs have different byte hashes but equal parsed JSON. The pilot GeoJSON and full tiles agree on 279 UIDs, dates and conditions. All closed end dates convert to stored half-open ends by adding one calendar day. Full tiles have 279 GLBs. The nine referenced comparison GLBs match their SHA-256 pins in both packages. Most dated pilot comparison shapes therefore use outlines or extrusions even when a corresponding live tile exists.

In the 1,391 comparison rows, 18 lack a BIN, 56 lack a BBL, 26 BINs repeat across 52 rows and 152 BBLs repeat across 321 rows. Three Queens pairs can pass the filter simultaneously under one BIN. Their intersections are all zero on the nominal scene grid. Their minimum polygon separations are 1.200 m for 4008474, 4.188 m for 4008478 and 2.236 m for 4519067. The 4008474 pair even has two identical “Former footprint” labels. A BIN-only deduplication deletes observations. Show UID and date range when distinguishing results. These gaps cannot prove real-world identity or establish a survey offset.

Three pilot metadata conflicts require provenance. BIN 2010278 has dossier BBL 2029660001 and tile BBL 2029660017. The [R1E city extract](../../research/r1/fifth/pilots/city.csv) supports lot 17 in both lot fields. The Arch dossier, tile metadata and released vertical extent give 24.4, 27.8 and 29.6 m respectively. The reservoir has 37.5 m in its dossier and 12.2 m in tile metadata. See [R1W](R1W_VALIDATION.md) and [R1 bounds](R1_PILOTS.md). Among atlas comparison names one earlier alias changed from 30-94 33 STREET to 32-17 31 AVE / 30-98 33 ST for `5zhs-2jue-454461-0`. These are competing or corrected labels. They do not verify an entrance.

## C03 · Replay eligibility

The [before](../../research/r1/twentyfourth/verification/results.json) and [after](../../research/r1/twentyfourth/verification/revised.json) receipts pin inputs and code. For each revision, 574 sample dates exercise 798,434 record-date pairs and 160,146 tile-date pairs. Samples include January 1 and December 31 in 1800–2026, both sides of subannual changes, leap day and selected comparison dates. The pilot tests include programmatic dates outside the normal slider's lower bound. The CSV joins constant intervals between these known change points. It is a boundary sweep, with no claim to have rendered each day.

The Node harness executes the actual source predicates, the pilot temporal method, UID selection and the minimap filter builder. The Python side calculates eligibility separately using the declared holds, the raw closed spans and independent rules for the proposed exceptions. Both revisions agree with their own expected rules on every pair. The two minimap filter expressions agree with the corresponding live pilot for all staged rows under the local expression evaluator. The ten existing withheld IDs and fifteen contested intervals stay unchanged. Those declarations are shared test inputs. Their historical accuracy remains outside the test.

| Record date | R1W default | Revised default | Revised street geometry | BX | BK | MN | QN | Separate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1924-07-01 | 552 | 548 | 545 | 19 | 54 | 205 | 270 | 0 |
| 1941-02-01 | 980 | 975 | 970 | 31 | 82 | 227 | 635 | 0 |
| 1977-10-05 | 1,087 | 1,082 | 1,077 | 33 | 85 | 254 | 710 | 0 |
| 1985-11-21 | 1,122 | 1,115 | 1,110 | 60 | 85 | 256 | 714 | 0 |
| 2024-07-01 | 1,292 | 1,284 | 1,284 | 172 | 91 | 274 | 747 | 0 |
| 2026-07-15 | 1,303 | 1,284 | 1,284 | 172 | 91 | 275 | 746 | 0 |
| 2026-12-26 | 1,313 | 1,313 | 1,303 | 177 | 92 | 289 | 754 | 1 |

Default means comparison shapes passing the date rule with disputed geometry off, plus the separate outline only on its explicit snapshot. Area columns break down the revised default. Street eligibility additionally requires polygon and height or mesh. In July 1924 three Queens outlines lack heights. At the snapshot the nine Manhattan points and separate Brooklyn outline account for the ten-record gap. A linked plinth study has its own representation.

* Twenty comparison schedules changed, as did 19 street schedules and eight detailed pilot schedules. The seven served garages without a footprint year remain out of the annual pilot. Six appear on the comparison snapshot. The seventh, 2127567, also requires disputed geometry enabled. The previous 1940 fallback supplies no reliable construction date.
* Eight undated current atlas rows, three dated 2026 and two current Manhattan records with 1800 fields now appear only on the explicit December 26 snapshot. A former Manhattan record with the same sentinel date is withheld. The snapshot is a study label without day-specific construction evidence.
* The detailed Arch composite now begins January 1, 1902. Comparison can still study the dedication from October 21, 1892 and the bronze milestones. In 1898, 1900 and 1901 the comparison only admits December 31. The detailed and comparison rules agree on January 1, 1986 for 2010282. No remaining case admits a live tile while its primary comparison row is withheld. The separate Brooklyn case is deliberately outside this comparison.
* Of the 44 never eligible by default, nine are disputed pilot rows. The other 35 are former footprints with 14 missing start years, eight missing end years, four reversed ranges, four equal years, two adjacent years, two wholly disputed intervals and one rejected 1800 field. Preserve these as research questions. The revised code distinguishes reversed dates and intervals without a full year. Former rows now describe a missing end as unknown.
* All 4,592 revised tally calls balance across the four primary areas, both disputed-layer settings and 574 dates. In 1,462 cases a synthetic missing-model count of one exercises the separate warning. These are text checks. No actual asset failed in this experiment. Source review also found the revised invalid-date branch preserves the last applied date and announces an error. The 2026 snapshot stays independent of the selected imagery, including a fresh switch from aerial to massing.

## Error and decision log

| ID | Risk | Challenge | R1W | Revision | Evidence | Residual | Decision |
|---|---|---|---|---|---|---|---|
| X1 | Omitted annex | 197 minus 95 | Said 101 outside | 102 including separate case | Survey and totals | Address dispute | Keep separate |
| X2 | False ID merge | BIN and BBL joins | Repeated keys | UID retained | Three coactive pairs | Identical labels | Require UID |
| X3 | Composite backdating | 1892 and 1901 | Full Arch present | Starts 1902 | Live and minimap | Phase timing | Separate schematic |
| X4 | False presence | 1985 and garage years | Early or lot-based | Common start or snapshot | Boundary sweep | No occupancy proof | No promotion |
| X5 | Ineligible selection | Invoke UID directly on hidden objects | Three callbacks | Zero, three positive controls pass | Method stubs | No click-path reproduction | Retain guard |
| X6 | Count implies visibility | Include every staged root | “Visible” and “models” | Date eligible and records | Source and tallies | No pixels measured | Keep categories distinct |
| X7 | Missing dates | Retired with reversed range | Never admitted | Explicit reversed dates | Four Queens rows | Source dates conflict | Review source |
| X8 | False precision | Height and lot alternatives | Dossier label on tile values | Tile label and identity note | Three source conflicts | Dated evidence pending | Preserve originals |

## Final browser evidence

The [secondary browser audit](../../research/r1/twentyfourth/verification/browser.json) checks the archived Chromium 156.0.8078.79 recording in `/workspace/scratch/r1x/viewer/capture/`. The pack SHA-256 begins `89c96be4`, and the report begins `b96fee23`. The reported index and all 44 JPEG digests match disk. The report logs no page, console or external-request errors. The original harness used the revised count table as one assertion source. To avoid simply repeating those assertions, this replay separately classified every primary UID using the independently checked intervals, raw fields, held list and disputed ranges.

* All nine categories agree in 84 saved filter panels, including eight panels with no eligible records. Across 21 dates, the 1,390 primary rows generate 29,190 classifications. Of these, 18,173 qualify for their sample date. This aggregate repeatedly includes the same records. Eighty-four are reversed date occurrences and 126 have no full intervening year. Each panel also reconciles the modern line and text-only totals. Brooklyn explicitly shows 102 outside its 95 primary rows and explains the single separate case.
* All 14 first selections identify the expected UID. Nine are withheld and five are visible. All 14 snapshot selections are visible. In the lightweight map, each of the four selected records is withheld on the 1924 filter and highlighted after switching to the snapshot while retaining the same aerial. The resulting eligible counts are 177, 92, 289 and 754 respectively. Each narrow capture and log shows a cleared date returning to July 1, 1951. The four 390 × 844 captures retain the warning and expose the deliberate mismatch with the 2024 mosaic.
* I inspected the 40 desktop and four narrow stills on contact sheets, with original-scale checks of small outlines and the Queens phone layout. Charlotte's live 1565 shape is absent on November 21, 1985. The representative Brooklyn 1892 case has a footprint on the 1924 image, separate from the detailed composite. The Manhattan newsstand is a very small orange ring in the later record view. The garage and 37th Street examples show why an address alone cannot fix an opening. At the image margins, some views contain large empty areas beyond the crop. The Queens and Manhattan narrow captures show part of an earlier scrolled button under the fixed date strip. Both invalid-date messages remain readable. This does not test tap targets or physical devices.
* As a **post-inspection check**, I projected each selected exterior ring to the desktop plan at 3× fit, centered on its bounding box. The 1,032 × 993 canvas starts at screen row 67. For the map I used its logged center and scale with the 1,011 × 865 viewport starting at (12,129). The script samples each segment at no more than one pixel spacing and looks for orange or gold within three pixels. All 6,809 eligible samples hit. None of the 3,483 withheld samples hit. An alternate outline shifted 20 pixels right matched at most 50% in any comparison and 12.15% in any map. Sampling was designed after looking at these JPEGs. It is specific to their layout, color and compression. It supports correct selection drawing on these views and provides no independent photographic registration or historical identity.

## Reproduce offline

Install the repository's viewer dependencies and use a Python environment with Shapely, NumPy, SciPy, Pillow and pytest. The default replay reads the original source from local Git objects. The second replay reads the checked-out viewer source. Both read archived data and rewrite only this verification directory's receipts. The initial negative fixture failed to import the absent module before implementation. Seven tests passed after implementation, including duplicate keys, missing rows, interval endpoints, comparison with earlier evidence rules and simultaneous identities.

```bash
d=research/r1/twentyfourth/verification
v=/workspace/scratch/r1w/viewer
python -B "$d/audit.py" "$v/pack" "$v/full"
x=/workspace/scratch/r1x/viewer
python -B "$d/audit.py" "$x/pack" "$x/full" --current
python -B "$d/browser.py" "$x"
python -B -m pytest -q -p no:cacheprovider "$d/test_qa.py"
```

This is a source-and-data audit. All staged roots are present in the harness. It does not execute the browser bundle, WebGL, MapLibre rasterization, actual pointer events, alternate Daylight rendering, network failure, occlusion or streaming. A direct UID call demonstrates a missing method guard in R1W even though ordinary picking traverses visible objects. The result gives no basis for releasing data or accepting any reconstruction round.
