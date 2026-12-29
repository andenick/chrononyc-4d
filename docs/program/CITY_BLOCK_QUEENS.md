# Queens parcel audit · private R1 · 6b3495a

**All three 1924 questions remain open.** The two South Ozone Park targets are garages. A separate Astoria address has a signed demolition for each of two structures and a later new-building permit reusing the main BIN. That sequence warrants a separate modern review. No edits to the reconstruction follow from this audit.

## What a shared year can mean

I compared the [survey strips](CITY_SURVEY_GAPS.md) and [Astoria challenge](CITY_SURVEY_CHALLENGE.md) with the city footprint, address, PLUTO, assessment and permit records. For each window I repeated the original footprint query with feature codes added. All 2,081 records matched the earlier responses on ID, BIN, mapped BBL, roof height and year, including multiplicities. The table counts current footprints with a reported year strictly between 0 and 1924. Retired records add 3, 2 and 6 respectively to the reader's three outline counts.

| Window | Current rows, all years | Building 2100 | Garage 5110 | Lots with candidates | Lots with exactly one of each among candidates |
|---|---:|---:|---:|---:|---:|
| QN1001 | 931 | 53 | 40 | 57 | 36 |
| QN1101 | 643 | 36 | 30 | 36 | 30 |
| Astoria | 507 | 165 | 42 | 165 | 41 |

Every one of the 107 pairs shares a year. The 2026 period 3 Finance roll counts one building on every paired lot. PLUTO counts two on 102, one on four and three on one. PLUTO and Finance years agree on all 258 lots and match candidate years on 256. These agreements cannot independently date the smaller footprint.

[OTI's field notes](https://github.com/CityOfNewYork/nyc-geo-metadata/blob/master/Metadata/Metadata_BuildingFootprints.md) trace most early dates to Finance RPAD. [PLUTO metadata](https://data.cityofnewyork.us/api/views/64uk-42ks.json) cautions about rounded years ending in 0 or 5 and describes footprint inputs to building counts. Preserve the reported year as a search clue. Require separate evidence for presence at exposure, rear structures and height.

## Six checks to run against dated block records

IDs are DOITT ID / BIN. Addresses correspond to the street building in Address Points. The garage shares the mapped lot. These are current parcel keys and do not establish historical lot boundaries or numbering.

| Site and reported year | Street address | BBL | Building | Garage |
|---|---|---|---|---|
| QN1001 1920 | 130-12 Lefferts Blvd | 4117250042 | 76351 / 4253953 | 1031358 / 4566412 |
| QN1001 1920 | 130-44 Lefferts Blvd | 4117250059 | 302093 / 4253968 | 1179094 / 4566424 |
| QN1101 1920 | 47-14 190 St | 4056070007 | 11371 / 4126771 | 1240074 / 4602835 |
| QN1101 1920 | 50-40 194 St | 4056470046 | 625499 / 4127625 | 1233689 / 4555997 |
| Astoria 1921 | 31-38 34 St | 4006230056 | 549982 / 4008914 | 1247726 / 4542433 |
| Astoria 1921 | 31-40 34 St | 4006230057 | 725853 / 4008915 | 1169212 / 4542434 |

In QN1001 the line crossing pale field divisions needs separate checks along the frontage and rear. In QN1101 check west and south separately across the map join. At 34 Street the lower pair over pale streaks needs a pre-exposure street or block view with both ends fixed. The public BIS filings and permit queries on these twelve BINs find only two A2 alterations, 400023443 and 402511117 at 31-40, filed in 1989 and 2006. A missing early record here cannot establish vacancy. Seek dated Queens new-building dockets by historical block, subdivision plats with revision dates and an independently registered image before changing the 1924 view.

## Two disagreements

* **115-34 117 Street, 4117090050.** Only garage 738491 / 4253427 (1901) clears the year filter. Building 538430 / 4253426 carries 1925, matching both parcel registers. Neither year proves the garage was present in 1924.
* **30-85 31 Street, 4006150002.** [R1E](R1E_ATLAS.md) correctly warned that garage demolition 421242989 alone cannot retire the main building. DOB also lists **421242998** for the three-story main, 80168 / 4008464. The separate one-story garage is 958572 / 4542387. Both document 01 records identify block 615 lot 2, prefiled 2015-12-14, permits issued 2016-10-06 and signed off 2016-11-20. Repeated job rows count once. Signoff bounds administrative status only.

New-building job 421943277 uses BIN 4008464 again and lists a 2021-08-04 start. Its variants propose six and seven stories. Period 3 Finance rolls show zero buildings in 2023, one dated 2022 with six stories in 2024–26 and seven in roll 2027. PLUTO reports seven. Roll labels are assessment years. Both OTI records still carry 1910 and Constructed. Quarantine the old heights and polygons for post-demolition review. Require a dated as-built outline and completion evidence before assigning a replacement.

I inspected the Astoria phased app strips for 2016, 2018 and 2024 alongside north-up source crops (16–42% across, 9–35% down). Look just east of the elevated line near 29–31% across and 20–23% down. Individual roof bands in 2014/16 give way to a pale connected patch with dark edge in 2018, darker ground in 2020 and a larger continuous texture by 2022/24. The repeated narrow overlay needs review there. Shadow, roof displacement and coarse pixels in 1924 and 1951 prevent a footprint verdict. This modern change is distant from the 34 Street question.

## Replay

The [receipt](../../research/citywide/queens-dates.json) holds exact public query URLs and SHA-256 values. Save each response unchanged as `<key>.json` in a private cache, including the Markdown response for `meta`. Run `python scripts/check_queens_dates.py CACHE --roofs ORIGINAL_FRAME_CACHE`. The optional second directory holds the three original site responses keyed by window code. The checker stops on source drift and verifies parcel totals and separate DOB events. Visual judgments need independent review. No image redistribution or release approval follows.
