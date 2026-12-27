# R1G · Union Square and Astoria archival checks

**A 2015 street-tree location can carry several distinct planting records.** In these two windows, 33 census IDs share coordinates with later records bearing a different genus or species name. Preserve the original census marker with its date. Withhold individual survival, exact replacement dates, crown growth and historical shade. A park plan or paving date can narrow the time of a change without fixing its geometry.

## Reused locations

[All 51 pairs](../../research/r1/seventh/atlas/reuse.csv) retain the census ID, creation date, status, name, longitude and latitude, Forestry point ID, planted date, recorded structure, name and computed separation. We compared every frozen 2015 record with every dated NYC Parks Forestry Tree Point inside a rectangle slightly larger than the census point extrema for each district. The test requires a strictly later planted date and separation under 0.1 m in UTM 18N. The greatest observed separation was 0.000685 m. This precision reflects shared digital coordinates and rounding. Survey accuracy remains unknown.

| Area | Census rows | Forestry rows | Dated Forestry rows | Later pairs | Census IDs | IDs with a conflicting name |
|---|---:|---:|---:|---:|---:|---:|
| Union Square | 527 | 846 | 65 | 26 | 23 | 20 |
| 33 Street and 31 Avenue | 480 | 674 | 105 | 25 | 21 | 13 |

The comparison looks at the first two Latin name tokens. Among the pairs, 33 differ in the first token, three in the second, five agree on both and ten lack a taxon. This screen ignores cultivar changes and does not resolve synonyms. Multiple Forestry rows may describe one event. Queens 311259 has two entries for June 8, 2017 with the same genus, one retired. Do not aggregate pairs as trees planted. Missing dates and moved points make this a lower bound on ambiguity.

### Four histories worth checking against imagery

- **MN 81403**. The 2015 honeylocust shares coordinates and a name with retired point 2112107 in space 2308858. Tree removal order 8615733 closed August 20, 2018 and stump removal 8790053 closed January 29, 2019. The same space records Ginkgo 6491691 planted July 15, 2019, now retired, and swamp white oak 14756877 planted January 3, 2024. The oak has a same-day contract transaction 1034111 even though order 20605226 remains pending.
- **MN 27817**. The census called this a Japanese zelkova. Retired point 1409098 at the same coordinates says Japanese pagoda tree. Order 8433096 closed October 29, 2019. Chokecherry 11145027 has a November 6, 2020 planting record and transaction 935279. The earlier records disagree even before the new planting.
- **QN 440415**. The 2015 littleleaf linden coincides with retired point 2505245. Removal 11008090 was cancelled. A different order, 20770234, closed June 13, 2023. Red maple 17586644 and transaction 1182683 agree on May 22, 2026. Order 29678181 remains pending.
- **QN 258068**. Norway maple 3360915 is retired. Red maple 17500952 and transaction 1181418 agree on May 21, 2026. Order 28417097 remains pending. A limb incident on the older point cannot date removal.

The cited closed removal orders lack actual finish dates and matching contract transactions. Preserve the administrative closure dates as such. Individual continuity needs an independent dated view or field record that distinguishes the exact bed and stem.

## Beds, work and location uncertainty

The narrower work-order windows in [receipts](../../research/r1/seventh/atlas/receipts.json) cover the park and immediate approaches to the Queens intersection. [Planting](../../research/r1/seventh/atlas/planting.csv) and [removals](../../research/r1/seventh/atlas/removals.csv) preserve all 108 and 110 relevant orders, including cancellations. Of 943 work orders, the selected planting orders all connect via inspection GUID to a planting space. The inspection can describe the previous occupant. A candidate planting requires exactly one match between a tree point's planted date and a same-order, same-contract transaction for one procured street tree in that space. Cancelled orders are excluded from matches. There are 31 candidate associations, 20 closed, eight pending and three in process. These tables belong to the same administrative system. Agreement here is an internal check.

- **31 Avenue toward 34 Street**. Spaces 6464885 and 6464886 on physical street 9130 connect via inspections 8166259 and 8166260 to orders 9468158 and 9468159. Contract QG-1119M records sidewalk bed preparation April 22, 2022 (958982, 958984 and 983529) and planting May 18 (958983 and 983530). Points 13026761 and 13026762 record two Magyar ginkgos planted May 18. The orders closed July 25. The block program summary BLOCKP records zero for this street. Program figures cannot establish a tree-free block.
- **Coordinate conflict**. Of 69 planting orders with usable latitude and longitude attributes, 66 disagree by over 10 m with their GeoJSON. For those two ginkgos the discrepancies are 30.94 and 40.22 m. Order, point and bed geometries agree to the displayed centimetre. A third May 18 planting, order 10429236, has a 7.22 m order geometry to bed difference and street codes 9131 versus 92655. No new trunk placement is accepted.
- **Park edge**. Three December 22, 2022 European hornbeams (13502436–38) have matching transactions 996290, 996293 and 996295. They lie inside the modern park outline. Their work orders say Park Tree while spaces 1584911–13 say Street. All three tree points are retired. Space 1584912 also contains retired plane tree 15811782 with a later recorded planting. Do not populate a present-day grove from this group.

## Union Square at the scale of a plan

The [January 1976 NYC Department of City Planning study, NYC DCP 76-01](https://archive.org/download/unionsquarestree00newy/unionsquarestree00newy.pdf) separates contemporary issues from recommendations. I inspected the original printed graphics in the cached PDF. Printed page numbers are four below the one-based PDF index.

| Printed source | What it supports | What stays unresolved |
|---|---|---|
| p. 4, oblique view | Canopied park, open central circle and peripheral parking | Capture date, individual species and exact paths beneath crowns |
| p. 25, Map 11 | Radial walks, play area south of the comfort station, stairs or access barriers at approaches, detached southeast traffic island | Precise grades, barrier measurements and opening dates |
| p. 28 | The study reports rescission of the 1974–75 design funds, a nonfunctioning fountain and high curbs with inadequate ramps | Exact shutdown date and individual curb locations |
| pp. 35, 37–38, Maps 14–15 and Fig. 3 | Proposals for a recreation platform above parking, new paths and landscaping, ramp access, regrading and changes to the island | No construction or completion claim |

I compared the above with the [NYC OTI imagery](../../research/r1/aerial/union_square/) privately at overview scale. The 1924 elongated paths and damaged northern strip make a direct transfer of the 1976 plan unsafe. In 1951 the radiating paths and open southeast triangle are discernible. In 1996 heavy foliage obscures much of the path network, with a broad paved apron north of the pavilion. In 2024 the apron has a patterned surface. Neither later view resolves the proposed court layout. Similarity of a central circle over time does not establish its use or permanence. No control point, grade or new mesh follows from this comparison.

NYC Parks project tracker TRACK for M089, updated December 23, 2026, records Evelyn’s Playground fence 1814111 complete at 100% in August 2026. Use month precision. Water, drainage and path project 10853 remains proposed at 0%. ZONE reports playground M089-01 at 0.3832 acres. ACT repeats the whole park's 6.51 acres on both rows. Union of the polygons yields 6.504 acres in UTM, in agreement with the expansion outline to three decimals. Keep one park total. PATH returned no trail record despite visible paths.

## Street surface chronology

[DOT in-house resurfacing](../../research/r1/seventh/atlas/paving.csv) preserves source row numbers from one, duplicate segments, project identifiers and actual milling and paving fields. Count work by reported span and interval. Repeated rows and overlapping street IDs do not establish additional resurfacing.

| Span | Recorded evidence |
|---|---|
| 31 Avenue at 33 Street | Node 41670 has paving end September 23, 2009 under Q2009-01-10. Q202301009 milled July 12, 2024 and paved August 9. Adjacent 67779 and 67781 agree. |
| 33 Street to Newtown Avenue | 67909 records paving ending November 24, 2004 and July 27, 2018 with duplicated rows. Q202501001 milled July 22, 2025 and paved August 20. |
| 33 Street to Broadway | 67780 records paving ending November 17, 2004 and September 6, 2013. Q202501001 milled July 22, 2025 and paved August 21. |
| Union Square East and South | M202205028 milled March 20, 2024. Paving ended April 16 between East 16 and Park Avenue South, April 17 between East 15 and 16 and from Broadway to East 15 on Union Square South. |

DOT's WKT field lacks an explicit CRS in the field description. A trial State Plane EPSG 2263 interpretation places the Queens node 0.92 m from the study center. Keep that proximity as a plausibility test. The dates rely on named locations and IDs. Project rows CROSSMN and CROSSQN establish contract context only. Do not date ramps from projected completion, copy block dates into the intersection, infer lane markings, or choose a 2024 surface state without the flight date.

## Decision register

| ID | Domain | Gap | Specification | Rail | Track | Wave | Quantitative check |
|---|---|---|---|---|---|---|---|
| AG1 | Survival | Shared coordinates | Retain census year | Truth | Trees | R1G | 44 IDs with later records, 33 conflicting names |
| AG2 | Planting | Stale status | Separate contract and order | Evidence | Trees | R1G | 31 matches, 11 outside closed status |
| AG3 | Geometry | Conflicting points | Withhold trunks | Truth | G | R1G | 66 of 69 above 10 m |
| AG4 | Park | Proposed work | Exclude unverified changes | Evidence | Plans | R1G | 0 plans promoted |
| AG5 | Surface | Flight date missing | Keep source intervals | Time | DOT | R1G | 2 dated node rows |
| AG6 | Removal | Missing finish dates | Keep closure separate | Time | Forestry | R1G | 0 finish dates inferred |

## Replay

In [the atlas directory](../../research/r1/seventh/atlas), run the local checks with Python. For a private regeneration use pyproj and Shapely 2.1 or newer. Set ATLAS to the private directory containing successful data responses named by receipt key, CENSUS to the frozen four-area R1G survey cache and OUT to a new private output folder. The initial test failed on missing planting.csv. The completed replay reproduced all four files byte for byte.

```sh
python -B verify.py
python -B reconcile.py "$ATLAS" "$OUT" "$CENSUS"
for f in *.csv
do
  cmp "$f" "$OUT/$f" || exit 1
done
```

Receipts record query URLs, retrieval time and successful response hashes. HTTP 400 entries preserve failed field or type selections superseded by SPACE, INSP, RESURFACEMN, NODES and C15. Census hashes come from [the survey receipts](../../research/r1/seventh/trees/receipts.json). Distances are metres. Local bed coordinates use the expansion origins. Nearest census IDs in the narrower planting table are diagnostics only. Use the separate full-window reuse test for conflicts. Source records were reviewed privately. No external release, rights clearance or community approval is implied.

## Private visual challenge

I opened the four histories above via independent loopback links in Chromium 156.0.8078.79 at 1320 × 910 with GPU disabled. The inspected Trees.html had SHA-256 `9b07c433ae7756b832376a3037848344a625d7d482fca46702e1a09e9046abc8`. Use fragments `#union_square/2015/81403`, `#union_square/2015/27817`, `#astoria_33_31/2015/440415` and `#astoria_33_31/2015/258068`. Wait for the requested ID and census status in the card. A fixed 380 ms delay sometimes caught the opening screen.

All four resolved screenshots had a visible selection ring, a separate 2016 aerial label and a readable warning. The Manhattan selections moved from southwest to northwest of the park. The Queens selections moved from west of center to the northeast. The names, dates, status, coordinates rounded to six decimals and diameters of 13, 5, 12 and 2 inches respectively match the census. Five subsequent dated planting references and two administrative closure dates matched the evidence above. These examples all satisfy the displayed one-metre warning and the tighter ten-centimetre test used here. No console or page errors surfaced. The picker clipped the end of the long common name for 258068, with both names intact in the heading below. These overview images cannot identify a stem, validate georegistration or establish later survival.

## Trees v2 · Independent review of all 99 enlarged views

**Use these views for context and for finding contradictions.** They do not support a single confirmed case of species replacement or continuous survival at the indicated stem. The best visible changes are at a Manhattan corner and on a nearby construction frontage. In Astoria, changing visibility of a tree in building shadow is a useful warning against reading a dark patch as an empty tree bed.

I inspected all 20 Union Square and 13 Astoria flagged census positions side by side across 2014, 2016 and 2024 using the supplied private v2 camera captures. This pass used the existing captures without another browser run. Each row of my private sheets showed the three original 512 × 512 images at native size with small ticks outside the center. I magnified the central 96 × 96 pixels in difficult cases using nearest-neighbor display. File and decoded RGB hashes matched both columns in the private panel manifest for all 99. Those checks establish consistency with the captured and expected pixels. The imagery and its expected pixels share a source.

[The capture script](../../scripts/qa_r1g_trees.py) centers the census point at pixel (256,256), using the integer part of its northwest-origin XYZ position. At zoom 18 and latitude 40.75°, the nominal ground spacing is about 0.45 m per pixel. A 512-pixel view spans about 232 m. The under-0.1 m record comparisons in this report are smaller than one displayed source pixel. The viewer's broader one-metre warning radius is approximately 2.2 pixels. Neither precision claim applies to placement on the ground. Eleven Manhattan and six Queens positions have out-of-mosaic padding on at least one side. Even the most constrained, MN 167321 with 212 columns of right-side padding, retains its center. QN 311315 has 208 columns of left-side padding. Ignore these solid margins when comparing change.

**Timing narrows the test.** Of the 36 different-name pairs, 22 planting records fall between the 2016 and 2024 image years, five fall in 2024 and nine fall after 2024. The 22 rows include two entries on the same day at QN 311259. Only the first group has unequivocal earlier and later image years in this comparison. Even for those rows, an intervening planting may already have been replaced before the next flight. The 2015 census itself sits between the first two frames. No panel records the precise day of a census observation.

### Union Square observations

| Census IDs | Comparison across the three views | Limit or next check |
|---|---|---|
| 63522 | A large green crown covers the curb just above the crosswalk in both earlier views. In 2024 the pale corner is exposed next to parked vehicles and a striped crossing. | Strong change in visible cover. The camera season, pavement markings and adjacent shadow also changed. Seek a dated ground view on each side of May 12, 2023 before linking the plane tree record. |
| 81403, 73238 | The same frontage has a broad bright roof in 2014, a cleared work area with equipment in 2016 and a built-up frontage in 2024. A row of green crowns remains in the first two views. The final view puts most of the frontage in deep shade with a bright strip near 81403. | These overlapping crops show one site transition. They cannot separate either January 2024 oak from the earlier plantings. The intervening 2019 ginkgo at 81403 falls between available observations. |
| 27817, 115121 | A small round green patch lies near each 2014 center, with darker foliage or roadside textures in 2016. The 2024 sidewalk is largely in shadow. | No resolution of the early name conflict at 27817. No positive plane tree identification at 115121. |
| 73186, 43736 | Early images show green cover at or immediately beside the center. The 2024 view shows vehicles and more exposed roadway, especially at the corner in 73186. | Distinguish the wider street change and foliage state from loss of a particular stem. |
| 25296, 30170, 32033, 39289, 63416, 63458, 115123, 136843 | Parked vehicles, roof edges and intermittent crowns flank the early positions. In 2024 broad blue-black shadows cover much of the street. At 115123 the nearby crossing markings remain a better locating feature than any putative crown. | Inspect leaf-on oblique photographs from the sidewalk. Do not infer a removal from these tone changes. |
| 232213, 232214 | Overlapping views on the same approach show a bright roof garden beside a shadowed curb. The roof vegetation and the street marker lie on different surfaces. | Neither of the two later dated records at 232213 can be identified individually in the image sequence. |
| 115044, 136663, 167321 | The 2016 frame at 167321 shows a green patch beside parked cars. The 2024 image has dark shadows. The other two also show less visible cover in the final frame. | The conflicting plantings date to 2025 or 2026, after all three views. A separate same-name 2021 entry at 167321 adds ambiguity. |

### Astoria observations

| Census IDs | Comparison across the three views | Limit or next check |
|---|---|---|
| 311315, 311259, 343483 | One intersection appears in all three sets. At 311315 a distinct small light-toned crown stands out against deep shade in 2016. It is hard to isolate in 2014 or 2024. At 311259 the crosswalk reaches the target, with markedly different striping in 2024. At 343483 the building casts a strong triangular shadow. | The 2016 crown predates the May 2022 ginkgo. No basis to identify it as that planting. The duplicate June 2017 records at 311259 cannot be counted visually. |
| 440415 | The 2016 panel exposes sidewalk next to a red vehicle. Both 2014 and 2024 place the center in shadow beside a roof edge. | The final panel falls between the June 2023 removal closure and the May 2026 maple date. It cannot establish an empty bed. |
| 258068, 258070 | The same long block shows a light sidewalk and parked vehicles in each layer. The 258070 center has a larger area of dark textured cover in 2016 than in 2024. | The 2026 red maple at 258068 is beyond the last view. The 2022 plane tree at 258070 remains unresolved against adjoining cover. |
| 205746, 205828 | A long roof shadow affects 205746 in 2014 and 2024. Near 205828 the center lies on the edge of the shadow near the crossing and elevated corridor. | Neither 2024 oak nor 2022 planting can be isolated by the patch of shade. |
| 295545, 422742 | Repetitive roofs, narrow sidewalks and parked cars leave very little visible ground. The 2024 crossing near 295545 is more heavily striped. | The December 2024 elm record at 422742 needs a known flight day before any before-or-after claim. |
| 205952, 256377, 421629 | Corner and midblock curb positions are mixed with changing vehicles and shadows across the three layers. | Dates of the later conflicting records fall in 2025–26. No post-planting view exists in this comparison. |

### Local registration challenge

I tested whether nearby intersection patterns remain reliable at the scale of the warning. In each unmarked PNG, convert RGB to grayscale using OpenCV. Take the 2014 square centered at the indicated integer pixel, excluding the upper index of each array slice. Search the corresponding later frame within ±12 pixels using normalized correlation (OpenCV TM_CCOEFF_NORMED). The table gives the maximizing offset in pixels for a 48 × 48 template and its score, positive right and down. I also repeated the test at 32 × 32 to check sensitivity. These are appearance shifts in convenience samples. They measure neither surveyed offsets nor ground error.

| Record | Local pixel | 2016 offset and score | 2024 offset and score |
|---|---|---|---|
| QN 205746 | 202,329 | (0,0) 0.428 | (−2,−1) 0.316 |
| QN 440415 | 344,87 | (0,0) 0.553 | (0,0) 0.409 |
| QN 258068 | 162,417 | (0,1) 0.520 | (−1,−1) 0.526 |
| QN 311259 | 277,228 | (9,5) 0.356 | (−7,3) 0.367 |
| MN 27817 | 402,155 | (0,0) 0.584 | (0,−1) 0.532 |
| MN 63522 | 257,281 | (0,0) 0.618 | (12,6) 0.309 |

At QN 440415 the smaller template also returned zero apparent shift on both comparisons. At QN 311259 the 2016 optimum moved to (8,−9) when the template shrank. At MN 63522 the 2024 maximum hits the search boundary and changes to (9,10) with the smaller patch. Repainted lines, moving vehicles, different lighting and repetitive stripes defeat local matching. Reject any automatic shift from this test. The next useful evidence would be several independently surveyed, stable sidewalk features and dated ground photographs with identifiable bed edges. No image alignment or historical acceptance was changed.
