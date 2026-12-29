# Reading 23 district maps beside the 1951 aerials

**Private round one study.** I inspected every county map for the Bronx, Brooklyn and Staten Island listed in the [1950 map index](../../research/citywide/census-index.json). I selected one square per sheet and compared it with a different 1951 aerial window in each case. The [23 comparisons](../../research/citywide/sheets-south.json) sample particular places. They leave most of the mapped ground unexamined.

| County | Sheets | Local comparisons | Wider context |
|---|---:|---:|---|
| Bronx | 7 | 6 | Hutchinson River flats |
| Kings | 9 | 6 | Spring Creek Park, Coney Island Creek, Jamaica Bay |
| Richmond | 7 | 4 | Mariners Harbor, Great Kills, Tottenville |

A **local** comparison uses a landmark in both views, such as a cemetery, airfield or curved junction. Interior detail can differ sharply. Holy Cross Cemetery has a long boundary next to small blocks. In the aerial, the mottled grounds end at a street beside close rows of roofs. The district sheet cannot identify those roofs. A **context** comparison uses the wider vicinity. At Great Kills the mapped railroad runs near Amboy Road. Another crossing is needed before identifying the dark diagonal in the app as this segment.

## Reproduce a comparison

1. Find the original JPEG by matching `file` to the end of a county map URL in the index. These are US Census Bureau maps held by [NARA](https://registry.opendata.aws/nara-1950-census/). I checked all 23 SHA-256 digests against the earlier [Bronx](CITY_BLOCK_BRONX.md) and [Kings and Richmond](CITY_BLOCK_MAPS_SOUTH.md) records. No household schedules were used.
2. Read `box` as x, y and square side in original scan pixels from the upper left. Keep the map orientation. Crop up to but excluding x + side and y + side. Charlotte uses 1,100 pixels per side and the other 22 use 1,200. Directions in each reading refer to the displayed image.
3. Match `code` to the 1951 row in [Block history](CITY_BLOCKS.md). I inspected the aerial embedded in reader `2ae3438c3fd8` alongside each crop. All 23 windows have full coverage. Open the aerial at the default scale, for example `#BX0291-1/1951/photo/dated` for North Brother Island. The [NYC OTI and NYS DOS mosaic](https://www.arcgis.com/home/item.html?id=bca6c3f866f844b490925cc9c26d2e40) is credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
4. Check for changes of scale, rotation, missing internal detail and seams before comparing the plan and raised volumes. The years describe the map series and mosaic. Individual copying and flight dates remain separate questions.

The [Charlotte test](CITY_BLOCK_BRONX.md) gave a 33.4 m root mean square error across six withheld junctions using the three-point fit and 17.6 m with a scale constraint. Neither fit supports placing walls. At Fort Wadsworth keep the reservation number 213 separate from the Army base listing 214 on Richmond sheet 1. At Hart Island keep the comparison to the shore. No individual burial locations, building dates, use or geometry are inferred.
