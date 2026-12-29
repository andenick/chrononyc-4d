# MN0902 · The running track at City College

**The 1930 date puts two present-day science buildings over a running track visible decades later.** The [private field reader](CITY_FIELD.md) withholds the three current footprint records below in **Date candidates** for years before 2015, in both plan and 3D. The unfiltered current register retains their original geometry, dates and heights. This correction applies only to that reader. The municipal data, baseline comparisons and production viewer remain unchanged.

The cutoff uses the first publication identified here that documents the pair together. It is a display rule. Exact completion dates for the individual buildings remain open.

## What to check

Open `#MN0902/1996/plan/dated` in the field reader. Look for the red oval and green infield east of center. Switch to the unfiltered current register to see the western wing intrude on the infield and running surface. Most of the eastern wing lies beyond the oval. Compare the shapes and space between them with 2024. In 3D the western wing obscures part of the field.

We visually compared the [baseline reader](CITY_MODEL.md) and corrected field reader captures at the same zoom and angle for all seven dates. Each pair below gives the measured outline count followed by the volume count for the entire window.

**The five affected dates each lost three outlines and three volumes.** The disputed forms are absent from the 1951 clearing and the 2008 bare oval. The 1996, 2001–02 and 2006 views expose the running surface and infield in both plan and 3D. All seven aerial panels are pixel-identical to their baselines. The complete three-view JPEGs for 1924 and 2024 also have identical SHA-256 checksums across the two runs.

| Mosaic | What the baseline shows | Baseline | With correction |
|---|---|---:|---:|
| 1924 | Neither curved wing is visible or modeled. | 47 / 47 | 47 / 47 |
| 1951 | Pale paths and dark patches under the modern shapes provide no clear match for the pair. | 91 / 89 | 88 / 86 |
| 1996 | The western outline crosses the bright running surface onto the green field. | 102 / 100 | 99 / 97 |
| 2001–02 | Both tall forms appear beside the clearly legible oval, with the same overlap. | 102 / 100 | 99 / 97 |
| 2006 | An uninterrupted green infield lies beneath part of the western volume. | 103 / 101 | 100 / 98 |
| 2008 | The oval is bare. Marks on the surface cannot establish the stage of construction. | 101 / 101 | 98 / 98 |
| 2024 | Two curved roofs flank a central gap. Their arrangement supports a modern comparison. | 86 / 86 | 86 / 86 |

## Which records are affected

Row numbers start at one in the pinned current-register response. Use the DOITT IDs for matching. A later query can return rows in another order.

| Row | DOITT ID | BIN | MapPLUTO BBL | Reported roof height (ft) | Identification |
|---:|---|---|---|---:|---|
| 69 | 1256116 | 1089111 | 1019570020 | 125 | Western wing, City College Center for Discovery and Innovation (CDI), campus map 14 |
| 58 | 1256117 | 1089110 | 1019570001 | 171 | Eastern wing, CUNY Advanced Science Research Center (ASRC), campus map 15 |
| 62 | 1249848 | 1088609 | 1019570001 | 27.30522561 | Low polygon around and between the wings, sharing the BIN of the new-building filing. Its function remains unresolved. |

The assignments follow relative positions and shapes on the [CCNY campus plan](https://www.ccny.cuny.edu/about/ccny-campus-map). The plan labels buildings by name and number. The BINs come from the [NYC current footprints](https://data.cityofnewyork.us/d/5zhs-2jue). The three polygons have no material pairwise area overlap. Their heights lack independent verification.

All three source rows report `construction_year` 1930. The [staging script](../../scripts/city_model.py) copies this value into each record. The [baseline date filter](../../viewer/city-compare.js) admits a current record with a known start earlier than the mosaic year and no end date. All three records therefore passed for every sampled date after 1924 in the baseline. The field reader applies the additional date check only to current MN0902 rows with the listed DOITT ID and BIN combinations and a reported year of 1930. Other records on this block also report 1930. The origin of that shared value remains unknown.

## Independent dates and their limits

- The NYC Department of Buildings recorded new-building job **104631819** at 85 St Nicholas Terrace, BIN 1088609, for a science research center. The prefiling date was December 22, 2006. Structural filings followed in December 2008. A June 2010 filing, **120386830**, names the ASRC/CCNY research center.
- The earliest temporary certificate of occupancy returned for job 104631819 is dated September 12, 2014. It applies to the job and cannot date completion of each wing. The same two datasets returned empty arrays for the two individual wing BINs. Those results leave gaps in the search.
- CUNY dates ASRC's founding to 2014. Its architecture notice of November 9, 2015 names both centers. CCNY identifies them as new South Campus buildings. Both notices refer to the same *Architectural Record* article and count as one publication trail.
- Seek dated construction photographs or wing-specific turnover records before assigning intermediate geometry or exact completion dates. The review remains open.

## Source checks

The [pinned window manifest](../../research/citywide/frame-sources.json) gives both register queries and all seven source tiles. Use the `MN0902` window and tile path ending in `/16/24615/19305`. The current response has 88 rows and SHA-256 `d3ae2017b2ba643cf27f269ef225d9c6ada2cc6fdcf42e683ec0be0c706e0828`. The baseline reader SHA-256 is `5a821e78b334efcbd68793c115a38fc080d59b378f55157b8295d50be25591ad`.

The verified field reader SHA-256 is `ac9f89bbf0e0811ae2a8572c358227fc2b97956e750d6ec66c5f83a585e6b611`. Chromium 156.0.8078.79 recorded no errors in this seven-date comparison. The [capture report](../../research/citywide/scene-campus.json) contains the per-date counts and image checksums.

These checksums identify the retrieved responses. Live pages and register responses can change. Source copies and visual comparisons remain private. No republication rights are assumed.

| Reference | Response SHA-256 |
|---|---|
| [CCNY campus map, August 2025](https://www.ccny.cuny.edu/sites/default/files/2025-08/CCNYMap_aug_2025.png) | `1f5db340a2e0f524b82e313470b70859b13352770118d0c8153799b8c4da220b` |
| [DOB job filings, BIN 1088609](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=1088609) | `0f08fbdcdba16f3a0d9d4b42794465b206f31e9190271ee84086aa617da5fd69` |
| [DOB occupancy certificates, BIN 1088609](https://data.cityofnewyork.us/resource/bs8b-p36w.json?bin=1088609) | `d69609822188449d3806e6cd0ec164783bbc023b79f4ec1f8cb8dc9ab73fdae1` |
| [DOB job filings, BIN 1089110](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=1089110) | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| [DOB occupancy certificates, BIN 1089110](https://data.cityofnewyork.us/resource/bs8b-p36w.json?bin=1089110) | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| [DOB job filings, BIN 1089111](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=1089111) | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| [DOB occupancy certificates, BIN 1089111](https://data.cityofnewyork.us/resource/bs8b-p36w.json?bin=1089111) | `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570` |
| [CUNY founding-year account](https://asrc.gc.cuny.edu/headlines/2026/06/small-center-big-science/) | `82f9c8697b5fa6bd09ece26f955262687d8edc44b2db70f9fd589a614486f7c0` |
| [CUNY architecture notice](https://asrc.gc.cuny.edu/headlines/2015/11/cuny-asrc-highlighted-in-architectural-record/) | `556403372a6464144814d69982c9ee2ea20a7e725e69813d9086c0213e396f26` |
| [CCNY South Campus notice](https://www.ccny.cuny.edu/news/cuny-advanced-science-research-center-and-city-college-center-discovery-and-innovation) | `aa036791269c64888a99b8f80468db06fdcf1bc35ac13f72e006de74645def57` |
