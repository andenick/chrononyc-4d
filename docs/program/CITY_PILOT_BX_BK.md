# Charlotte Street and Eastern Parkway in the seven-date reader

**Keep the historical geometry open.** The most serious gaps are the missing prewar Charlotte Street rows, the tall candidate above apparently open ground in Brooklyn in 1924, and the complete 1 Grand Army Plaza mass shown against a disrupted 2008 roof site.

I visually compared 42 desktop captures from [the reader test](../../scripts/qa_city_compare.py). Each row below covers the aerial, the date-filtered plan and the matching 3D view. I cross-checked the aerial sequence against [the original tile review](CITY_INPUT_QA.md) and enlarged the school, curved Bronx corner, Brooklyn tower site, library and Arch. Positions refer to the north-up plan. Counts are plan records / 3D volumes from the browser. The date filter checks reported years, including both years of the composite. It cannot reconstruct the shape of a building at the time of exposure.

## Charlotte Street, Bronx

| Mosaic | Counts | What changes between the image and model |
|---|---:|---|
| 1924 | 6 / 6 | The aerial shows repeated roofs along the inside of the bend and two long lines of roofs at lower right. Only the school and five shapes at the lower-left edge rise in 3D. The resulting broad gap contradicts the visible density. |
| 1951 | 16 / 16 | The school outline’s long upper edge crosses the dark strip above the light roof. The central projection also sits high against the image. Only one isolated mass occupies much of the densely built arc to its left. Check displacement separately from the missing rows. |
| 1996 | 119 / 119 | The dark angular roof crossing the lower-center rounded block has no outline or volume. The orange wedge on the opposite side of the street covers a different property. Do not transfer that date or footprint across the road. |
| 2001–02 | 119 / 119 | The rounded block still has a dark crosspiece and a leg extending down its right side. Both sit flat on the aerial in 3D, beside the much smaller modeled roofs across the street. Retired rows 4, 7 and 8 under BIN 2010271 lack start years. Their omission explains a filter gap but cannot prove the observed shape’s identity. |
| 2006 | 121 / 121 | A pale curved roof and right extension enter the model as rows 69 and 67. The plan bridges part of the deep dark opening in the middle of the curve. The smooth 3D cap hides that discrepancy. Check the inner roof return before closing the opening. |
| 2008 | 121 / 121 | The curve now has a pale inner surface interrupted by a narrow dark slot. The same 3D cap cannot express that break. At the school a distinct lower projection faces the yard while the model carries a single roof across both parts. |
| 2024 | 123 / 123 | A light return fills part of the former parking area at the bottom. The added left leg is consistent in plan with row 68, BIN 2126638. The school’s white main roof and inset yard projection still become one flat 26.31 m volume. This conflicts with the stepped form in the independent height study. |

For the school, [the two-survey check](R1I_HEIGHT.md) distinguishes a 23.2 m main surface from a 10.1 m projection. Those observations cannot date the steps in the earlier aerials. For the lower corner, [the permit and occupancy review](R1N_PILOTS.md) separates the later left leg from an earlier low footprint with the same BIN. Seek an oblique showing the opening and separate wings.

## Eastern Parkway, Brooklyn

| Mosaic | Counts | What changes between the image and model |
|---|---:|---|
| 1924 | 50 / 49 | On the wedge immediately east of the oval, current row 2, BIN 3259310, places a 42.36 m block over mottled ground crossed by a thin angled line. No corresponding broad roof is clear. Test the reported 1920 date and the site’s earlier footprint before using this conspicuous extrusion. |
| 1951 | 68 / 67 | At that site the pale square and dark perimeter sit left of much of the turquoise rectangle. The tall proxy obscures this offset. South of the avenue, two bright curved bands inside the library plan also disappear under a single flat cap. |
| 1996 | 69 / 68 | Parking stripes and cars occupy the western corner next to row 2. The later tower is correctly withheld. On the library the light curved roof has a distinct front projection and several lines of relief. The single-height extrusion erases them. |
| 2001–02 | 69 / 68 | The western corner still shows parking. South of the avenue the dark library roof reveals nested curved edges and an inset near the angled wing. The outline follows the exterior only. The same flat 3D mass as in 1996 conceals those breaks. Color change alone cannot establish rebuilding. |
| 2006 | 70 / 69 | A broad dark patch replaces the parking rows at the tower site. The filter still excludes the 2006 record. The exposed patch is ambiguous and gives no measured height. Across the avenue the library’s curved bands remain visible inside the one-level volume. |
| 2008 | 71 / 70 | The filter now extrudes row 13, BIN 3395389, to 46.94 m. The southern end shows irregular bright clutter beside a darker strip. It lacks the regular roof pattern seen in 2024. A finished full-height envelope is premature on this evidence. |
| 2024 | 71 / 70 | The long tower roof has a grid of inset rectangles and an offset southern return. The model gives the entire notched footprint the same elevation. The library’s broad pale roof also shows different sections that its single extrusion merges. |

Check row 2 against a period footprint and a second camera before inferring displacement or a false year. For row 13, [the existing address and permit study](R1N_PILOTS.md) separates the 2006 permit from later roof evidence and finds a lower shoulder. Neither the photograph nor a permit fixes a completion day.

## Arch control

The Soldiers’ and Sailors’ Memorial Arch, **BIN 3347227**, remained a **plan-only footprint** in this reader at all seven dates. Current row 66 has a reported height of 23.16 m. The [reader](../../viewer/city-compare.js) and inspected compiled bundle explicitly skip this BIN before extrusion. Every Brooklyn capture has one fewer volume than plan records. The small turquoise footprint appears immediately south of the oval. In enlarged oblique views, the aerial and its changing shadow remain visible there with no raised proxy. No conclusion about camera registration or the historic shadow follows.

## Capture identity

The private HTML SHA-256 was `2e90ee4a0a548db481d8c79c70fb575a5f055482fd64f1f0613ad1f9fbedeab5`. All 42 PNGs matched the checks report. Concatenating their lowercase SHA-256 strings without separators and hashing the ASCII result gives `783ab4fe56717392a3c2a179268d690a79d635b852f881aba6c267a5b25539f9`. Order is Charlotte Street followed by Eastern Parkway, ascending mosaic date, then aerial, dated and 3D. These observations apply to that build alone. The [source inputs](../../research/citywide/frame-sources.json) retain separate URL and digest evidence. No round, geometry or public release is approved.
