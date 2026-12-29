# Brooklyn and Staten Island · 1950 district maps · private R1

**Three locations remain open.** I inspected nine Kings and seven Richmond County sheets from the public US Census Bureau [NARA 1950 collection](https://registry.opendata.aws/nara-1950-census/). I used only county map URLs in the district index. No population schedules or household data were accessed.

I checked all 12 [app comparison rows](../../research/citywide/block-views.json) and their hashes in reader build `20f1f761187b`. Compare the north-up aerial, enlargement, plan, tilt and year omission for 1924, 1951, 1996 and 2024. Coordinates are original JPEG pixels measured from the upper left, excluding right and lower limits. Census blocks, enumeration districts (EDs) and tax lots use different identifiers.

## Detailed comparisons

**Eastern Parkway · Kings 2.** At (4330,2710)–(6220,4260), Grand Army Plaza meets the eastbound corridor above the Brooklyn Central Library label. St Johns Place borders the wedge carrying orange 1458 and dark 7. The neighboring wedge above reads 1457. Use 24-1458 as a search lead. The library label fits the position of the 1951 curves that disappear beneath the broad model cap. The map cannot establish their roof profile. In 1924 a 42.36 m mass on the opposite side stands over mottled ground. The 1915 test leaves it in place because its recorded start is 1920. Check BIN 3259310 against a separate dated block plan. Keep the Arch flat.

**Wallabout · Kings 1.** At (2050,5050)–(4300,6700), the basin has forked shoreline strokes and a US pierhead and bulkhead line. Orange 524 lies on the tract 543 side, while 521 and two circled S marks lie on the tract 541 side. The special-area list at (60,2240)–(3380,5040) distinguishes Navy Yard parts 24-522 and 24-524 from Naval Hospital 24-523. Avoid assigning all structures to 524. The generalized outline cannot distinguish the 1924 market rows from the ribbed roofs around the 1951 crossing. Compare [the two obliques](CITY_BLOCK_BROOKLYN.md) with a plan showing both banks and street changes.

**Fort Wadsworth · Richmond 1 and 3.** Sheet 1 at (4050,5500)–(7880,7470) lists **43-214 Fort Wadsworth Army Base** as a special enumeration area. On sheet 3 at (5900,3750)–(8340,6470) the Government Reservation has orange **213**, circled tract 18 and a circled S. Retain both references separately. The blank interior offers no building inventory. The 1924 aerial shows an angular enclosure despite zero outlines. A horizontal break crosses it in 1951. Omitting 1931 removes all 11 volumes in 1951 and 1996 and all ten in 2024. No common construction date follows.

The missing eleventh record is [SI9561 retired row 1](../../research/citywide/frame-sources.json), DOITT 496149, generic BIN 5000000. I verified the original response hash and replayed `city_model.roof_data` with the retired flag. Its clipped polygon spans 61.01–72.22% across and 0–5.95% down. The recorded 2011 end explains the filter change. Check that northern sliver in an extended frame against a dated fort plan before inferring removal or connecting it to the western roof.

## Scan receipts

All 16 originals were viewed at overview scale. The four detailed sheets above received additional inspection. Other sheets serve as geographic context. The hashes cover the full downloaded JPEG bytes.

| NARA county sheet | Visible feature or limit | SHA-256 |
|---|---|---|
| [Kings 1](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351a.jpg) | Basin piers, special-area list and hospital label | `2a96c0903eec2844de65fcb709b2f34609625de6f379f72c8bf709af1feecbfd` |
| [Kings 2](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351b.jpg) | Plaza oval, wedges and library label | `c154dacaa2b5b468424a8b61c5677444df58c48aea2860040d7f31e48d491df7` |
| [Kings 3](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351c.jpg) | Diagonal boundary separates dense street grids | `f6fbace076a363e48b798bfcd81139819374600c9b4095899609a734f2b2e553` |
| [Kings 4](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351d.jpg) | Narrow strip turns north above Jamaica Bay | `e40615e6859df1c5ca730b95585cff354922595f490850e48ba3b9de8434d8b2` |
| [Kings 5](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351e.jpg) | Central fold beside a labeled cemetery | `69f484b86a1a0174bd3b4b5e5e1569b15337f286b4cf74df53a5fabd7f213d01` |
| [Kings 6](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351f.jpg) | Fort Hamilton near the southern shore | `16ba2fec150820773d5edb97fcd738c92c1092f6fa37c048ac12eb5f4de5a1c3` |
| [Kings 7](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351g.jpg) | Gravesend Bay curves toward Coney Island | `deb5a971a7b38e244e2dc73511ed35d84f02f7fbc6b19682a9e6db0e4477b8f8` |
| [Kings 8](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351h.jpg) | Sheepshead Bay and Floyd Bennett Field across the fold | `437c7159ebb1428661578031ec37e3304a2f8756dd42e9ef637d39011d17cf41` |
| [Kings 9](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Kings/16-a2-010-04351i.jpg) | Jamaica Bay marshes and island coverage note | `5a0b91cc4b1c86dc452421694c6b2effc52b3644af132551b85910aa6e8dd329` |
| [Richmond 1](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459a.jpg) | North shore and special-area list | `f47c46693ba62ba8d22da17f8bdc9e973fd6179e6b3ccc0fba497e7d34f68c07` |
| [Richmond 2](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459b.jpg) | Newark Bay above rail fan and cemetery | `3262444687c89c4598bebdb49c22ca1e0662c5d94bc056fd07eecef22af0a525` |
| [Richmond 3](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459c.jpg) | Government reservation and offshore inset | `79792d46a9574ce53bac0981edfa2c2f64c29c908b11bc8814d2e156fdc8b90d` |
| [Richmond 4](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459d.jpg) | LaTourette Park and the grid near Great Kills | `cd7f63bdb69d2a62d02aeab3a0524b42c64c5b9a78f2c798eeedd19a035a614b` |
| [Richmond 5](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459e.jpg) | Arthur Kill shore and irregular interior district | `1212704b39d0536e49f2e833019a2ccb688d65974c4bd97d9b3c9e601b07277a` |
| [Richmond 6](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459f.jpg) | Street grid along Raritan Bay | `61ed46f56f877a2f4d163f226c936618d1ecc306e508532c817f7e209346b0e1` |
| [Richmond 7](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459g.jpg) | Cemetery and street grid near Princes Bay | `764a5f1bf4b5e2655c753662b4b3eba0c1454d4a4b50b6e5bbfc62be027c14cd` |

Private QA files `south-Kings.jpg` and `south-Richmond.jpg` use cropped and resized map details, and [NYC OTI and NYS DOS aerials](../../research/citywide/block-sources.json) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No publication approval or geometry change.

## Second review of the Brooklyn comparisons and phone PDF

I checked all eight [capture hashes](../../research/citywide/block-views.json) for BK1602 and BK1201 in build `2ae3438c3fd8` and compared all five panels per row with [the earlier readings](CITY_BLOCK_CHALLENGE_OTHER.md). I decoded each window’s vectors and compared the omitted DOITT IDs under the [dated filter](../../scripts/city_blocks.py).

**BK1602 · Brownsville.** The 1924 pale rectangle and 1951 angled roof groups are visible even where the model leaves ground exposed. Crosses on both sides of the street are easier to pick out in 2024 than in 1996. At all four dates the 1910 test removes only DOITT 169191, clipped to the westernmost 3.31% of the frame. That test cannot settle when the central crosses appeared. Check a dated site plan against their wing junctions.

**BK1201 · Sunset Park and Borough Park.** The small triangle survives the shift from sparse ground in 1924 to dense rows in 1951. The orange square in 1996 remains visible in 2024. Its record, DOITT 186092, reports 1955–2025. The same 26 IDs drop out in all four 1920 tests. Western gaps stand out visually, but 17 omitted outlines lie wholly east of the frame midpoint. Check the square separately against a dated survey before interpreting its end date.

I inspected all six revised pages of `District-maps.pdf` (SHA-256 prefix `96a3a8038a22`). All 18 embedded JPEGs matched crops regenerated from the cited scans and 1951 app captures. All 36 link targets matched local source records. I did not test live network availability. The revised Charlotte caption distinguishes the inner row from nearby raised blocks. The retired-record links matter because pages 1, 2, 3 and 6 include 3, 10, 1 and 1 retired volumes respectively.
