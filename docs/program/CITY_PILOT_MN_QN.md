# Union Square and Astoria pilot review

**Keep all 14 cases open.** The most consequential mismatch is in Astoria in 1924. The model raises two ranks of buildings over a pale tract with crossing paths. At Union Square the model leaves the southeast block flat in both early layers despite visible roof patterns. Neither finding establishes an exact construction or demolition date.

## What I compared

I inspected 42 Chromium captures from the private [comparison reader](../../viewer/city-compare.js), three for each location and date. I compared the aerial, the date-filtered outlines and the oblique 3D view with the first two rows of the independently assembled input sheet. The scan seam across Union Square in 1924, the bright plot south of the park in 1996 and the diagonal block pattern in Astoria appear in both assemblies. These checks establish visual correspondence. The sheet and reader use the **same aerial inputs**. The outlines and masses share the **same registry records**. Repeated appearances supply no independent historical confirmation.

Table positions use the north-up plan. Counts are selected records / extruded records. C and R refer to one-based current and retired rows in the relevant pilot's [pinned responses](../../research/citywide/frame-sources.json). Construction must precede the selected year. A retired row also needs a demolition year after the entire layer interval. The 2001 key spans 2001–02. A candidate without usable height can appear only in plan. An unmodeled surface retains the aerial texture in 3D, so a visible roof in that texture may have no solid.

## Union Square

| Layer | Plan / 3D | Visible discrepancy and next check |
|---|---:|---|
| 1924 | 98 / 97 | The southeast wedge contains several dark roofs and pale crosswise forms. No comparable building group rises there. Look for predecessor footprints. Exclude the eight near-white scan rows farther north. |
| 1951 | 114 / 113 | The northeast end of the park now carries a short candidate block, but the bright roof group across the road at the southeast is still flat. The dark band across the park's south edge cannot establish the missing heights. Seek period elevations and a separate flight. |
| 1996 | 132 / 131 | The southeast block now has several small square roof features and dark recesses. C97, BIN 1083247, renders as one flat-topped 83.52 m extrusion. Check roof levels and setbacks independently. The pale southern plot alone cannot date C21. |
| 2001–02 | 134 / 133 | At bottom center, C21 covers a light roof band, a deep dark return and a green patch. The clipped 79.24 m solid assigns one height across them. Extend the frame and compare plans before treating the green patch as a terrace or open ground. |
| 2006 | 134 / 133 | At about 15% across and 72% down, a brown striped strip breaks the white roofs. Neither the dated outline nor the 3D wall spans it. C36 starts in 2006 and R4 has no start. Check construction progress against the exposure before choosing a state. |
| 2008 | 135 / 135 | The park's upper end has a pale disturbed surface and a blue patch. C136 rises as a complete short block across the patch. The material and condition of its roof remain unclear. Seek a dated work photograph. |
| 2024 | 137 / 137 | Near 17% across and 28% down, mottled roof or work surfaces lie between candidates. The gap remains in 3D. C89 starts in 2024 and R7 has no end year. Resolve the two records against a site log before filling the street wall. |

## Astoria, 33rd Street and 31st Avenue

| Layer | Plan / 3D | Visible discrepancy and next check |
|---|---:|---|
| 1924 | 213 / 212 | Near 46% across and 84% down, the pale tract and paths lie under a regular double row of candidates. C60 and C132 carry 1921 starts. Compare a contemporary lot map and independently dated flight before accepting either row. |
| 1951 | 455 / 452 | At about 30% across and 72% down, broad dark rectangles interrupt the finer roof rhythm. A gap between modeled rows leaves this cluster flat. Seek earlier structures at the later C429/C433 sites. |
| 1996 | 488 / 485 | A long bright rectangle with repeated parallel marks lies along the western corridor. C410 renders a uniform 21.10 m slab. Determine whether those marks are on an elevated deck, roof or ground before interpreting the mass. |
| 2001–02 | 496 / 493 | Two contrasting rectangular surfaces, white above gray, remain clearly visible around 30% across and 72% down. Neither has a matching central extrusion. Check predecessor records separately from the two 2012 starts. |
| 2006 | 497 / 496 | Above the central crossing, a sequence of bright narrow roofs continues through breaks in the outlines. In 3D isolated orange and green masses leave much of that frontage flat. Check the block around C361 and R1 against dated alterations. |
| 2008 | 497 / 497 | Near 48% across and 24% down, a pale rectangular roof still appears in a break in the candidate row. C361 starts and R1 ends in 2008. The apparent gap in 3D cannot resolve which structure stood at exposure. |
| 2024 | 506 / 506 | The segmented bright run replacing the earlier white and gray pair now has C429 and C433 outlines. The two solids simplify internal dark breaks and roof equipment. Check parapets and steps against a second angle before using the reported heights as a roof profile. |

## Independent photographic controls

I rechecked these source images against their recorded digests and inspected the images separately from the aerial sheets.

* [Union Square, 1895 edition](https://archive.org/download/greaternewyorkal00rand/greaternewyorkal00rand.pdf#page=46) shows the Washington monument on a fenced island with roadway between it and the trees. The photograph's capture date and the later position of the pedestal are unresolved. The [2018 west side](https://commons.wikimedia.org/wiki/File:14th_St_Bway_td_(2018-03-22)_07_-_1,_5,_15_Union_Square_West.jpg) and [2019 south side](https://commons.wikimedia.org/wiki/File:14th_St_Union_Sq_W_td_(2019-10-28)_01_-_8_Union_Square_South.jpg) show stepped upper volumes and adjoining lower shopfronts. They test the limits of flat extrusions without dating earlier wings.
* [Emilymc25, Astoria, 1 October 2008](https://commons.wikimedia.org/wiki/File:Astoriaqueens33rdand31st.jpg) shows a red corner parapet with pale diamonds, an awning and a taller light wall behind. These details are absent from the massing study. This separate view controls the corner's appearance only. It cannot identify C361 farther up the frame or establish a parcel height.

See the [photo register](../../research/citywide/photos.json) and [modern credits and licenses](../../research/citywide/modern.json) under `ph-ny46`, `mod-33-1`, `mod-33-2` and `mod-23-2`. Neither location has a calibrated camera match here.

## Review receipts

All 42 captures matched their entries in the private `checks/result.json` generated by [qa_city_compare.py](../../scripts/qa_city_compare.py) in Chromium 156.0.8078.79. I independently counted candidates from the staged rows and compared them with the recorded 1360-pixel viewport results. Capture names follow `{union_square|astoria_33_31}-{year}-{aerial|dated|3d}.png`. See [input QA](CITY_INPUT_QA.md) for source and crop checks.

* Reader SHA-256 `2e90ee4a0a548db481d8c79c70fb575a5f055482fd64f1f0613ad1f9fbedeab5`
* Input sheet SHA-256 `358d1249d452f94c53eb6934fb044b421f8386bf63c67763e34de119150a1f6e`
