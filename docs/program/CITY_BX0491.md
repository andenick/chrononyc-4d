# BX0491 · What supports the Macombs Dam Park track?

**Open challenge.** A parking structure could support an outdoor track. A solid pale top in the private 3D reader hides the running surface. That visual disagreement alone cannot tell us whether to lower, reshape or remove the volume.

## Reproduce the discrepancy

Open `#BX0491/2024/plan/dated` in the [field reader](CITY_FIELD.md) and compare **Aerial**, **Outlines** and **3D** with the [seven-date reading](../../research/citywide/scenes-north.txt). The [2006 diamonds](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2006/MapServer/tile/16/24612/19309) give way to [disturbed ground in 2008](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2008/MapServer/tile/16/24612/19309). The [2024 aerial](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer/tile/16/24612/19309) shows an open red oval around a green field south of the sweeping road.

In the [pinned current-register response](../../research/citywide/frame-sources.json) for BX0491, row 9 of 11 is **DOITT 1290617, BIN 2130575, BBL 2024990001**. Its single polygon has no interior rings. Reported construction year is 2010 and roof height is 16 feet. It first qualifies for the 2024 sample. The clipped stadium at the right edge is separate, row 10, DOITT 1101384.

To repeat the point test, scale the full north-up Web Mercator tile to 320 × 320 pixels. Count from zero at the upper left. Pixel centers (199, 184) on green and (152, 197) on red fall inside row 9 alone. The southern diamond at (224, 270) falls outside all 11. The source response SHA-256 is `9efd4db33cc1c6720c9afe6b6288a6e0b841416b41bd3ceedbf38cdc8398aa95`.

## Independent municipal checks

- [DOB filings for BIN 2130575](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=2130575) identify new-building job **210022660**, document 01, 30 East 161 Street. The prefiling date was November 13, 2007. The proposal listed three stories and 25 feet. DOB recorded sign-off on November 16, 2011. The filing lists lot 00100 while its BBL ends in 0001. Follow the BIN and job number across that inconsistency.
- [DOB permits](https://data.cityofnewyork.us/resource/ipu4-2q9a.json?job__=210022660) include a new-building record (`permit_si_no` 2062258) issued June 24, 2008, with later issues in 2009 and 2010. The mosaic year cannot establish which work was complete at exposure.
- [MapPLUTO](https://data.cityofnewyork.us/resource/64uk-42ks.json?bbl=2024990001) gives the same address, NYC Parks ownership, G1, four buildings, 213,669 square feet of garage area and year built 2008. The lot also contains footprint IDs 1190590, 1198672 and 1192445. Lot totals cannot assign a deck to one polygon.

**Next test.** Obtain an as-built garage section, track opening record and surveyed street and track elevations. If the deck supports the track, preserve its structure and represent the athletic surface above it. If the track is at grade, test a buried or partly buried footprint against the section. Keep the date, height and surface treatment unresolved pending that check.
