# Astoria and Union Square on the 1950 census maps

**29 December 2026 UTC · Private R1 review · No geometry approval**

I visually screened five [NARA county maps](https://registry.opendata.aws/nara-1950-census/) and examined both relevant sheets at native resolution alongside the [final reader captures](../../research/citywide/block-views.json). The [New York index](https://nara-1950-census.s3.amazonaws.com/metadata/json/ny.json) supplies the geographical descriptions for the district numbers below. Map and description belong to the same Census Bureau source family. The maps establish street relationships. Neither sheet gives a surveyed building outline. No individual schedules were used.

## Astoria · 33rd Street at 31st Avenue

On [Queens page 4 of 14](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Queens/16-a2-025-04453d.jpg), start at pixel (2470,3180) in the 6504 × 7492 scan. Use an 810 × 560 crop from this upper left corner. The north arrow on the full sheet leans left. The crossing falls at the northwest corner of hatched block 5, immediately right of the orange 105. North of 31st Avenue the corresponding labels are 64 and 65/66. South of it, in tract 61, ED 41-105 occupies the block between 32nd and 33rd streets down to Broadway. EDs 41-103 and 41-104 split the next block east. Hatching directs readers to a detail map. A fold across Broadway complicates checking the far end.

The short run of dark marks with pale ground beyond in the 1924 enlargement contrasts with long ranks in 1951. Omitting 1921 removes 36 volumes at each of the four dates. The cleared strips expose roof texture even in 1996 and 2024. The one-year assignment cannot establish which structures stood in 1924. In particular, ED 41-102 uses number 3138 **on 35th Street** as a boundary. Do not transfer it to [31-38 on 34th Street](CITY_BLOCK_QUEENS.md). Seek a dated lot drawing distinguishing the street building from the garage. No clear copy date was established for this sheet.

## Manhattan · Union Square

[New York page 4 of 4](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/New_York/16-a2-010-04400d.jpg) explicitly dates this duplicate of a 1950 office map to **30 June 1953** in the lower right. Use the same crop size starting at (3060,375) on the 6649 × 7492 scan. The rounded park end points toward 14th Street. The small triangle at its right carries block 16 beside 15. Both are in ED 31-72. The index places that district east of Union Square East, north of East 14th and across a step at Irving Place. ED 31-74 lies across 14th. The numbers are census blocks, separate from tax lots.

The southeast wedge has several roof breaks below the 1924 white band and a pale surface beside a long shadow in 1951. The plan leaves much of this area bare in both views. By 1996 a large volume survives omission of 1900. It also survives in 2024. The triangle identifies a junction but cannot date or size this volume. Check the two blocks separately against a dated building plate and an oblique view tied to 14th and Irving before assigning any earlier walls.

## Inspection receipts

US Government work, [legend guidance](https://1950census.archives.gov/howto/ed-maps.html). SHA-256 values below cover the original JPEGs. Three county sheets were excluded after checking their geography. The [frozen catalog](../../research/citywide/census-index.json) predates this additional review.

| Sheet | Coverage checked | SHA-256 |
|---|---|---|
| [16-a2-025-04453a.jpg](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Queens/16-a2-025-04453a.jpg) | Fort Totten and Little Neck Bay | `292ee5473a81cad41e8981a16a5b5cc1a6bf4eea61db954ddbf777b4a959902a` |
| [16-a2-025-04453c.jpg](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Queens/16-a2-025-04453c.jpg) | La Guardia Field and Flushing Meadow Park | `10b1a793d2833be7de72245431e7e41a7906ad74624c3df65b139afc16eff441` |
| [16-a2-025-04453d.jpg](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Queens/16-a2-025-04453d.jpg) | Astoria | `91ce3056c6740144530d145455bec9cd6873309b9fce94c3f223fb56c910f845` |
| [16-a2-010-04400c.jpg](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/New_York/16-a2-010-04400c.jpg) | Central Park and Midtown | `9f3309184fb6eba27e16fe764f6e0d238fd5e4a24297b2073308bba608700bd7` |
| [16-a2-010-04400d.jpg](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/New_York/16-a2-010-04400d.jpg) | Union Square | `3741ac38b456a89672db87df71eca11b9f03a81238847f7cf896e50cfb54ce74` |

The private comparison sheets `north-queens.jpg` and `north-manhattan.jpg` place unrotated map crops above their original four-date app strips. The two sources differ in orientation and scale. [Aerial sources](../../research/citywide/block-sources.json) are NYC OTI, NYS DOS and NYC, cropped and overlaid under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Replay `astoria_33_31` and `union_square` at 1924, 1951, 1996 and 2024. Compare the dated plan and orbit against each omission view. No map registration or height inference was applied.
