# Early 2000s aerial checks across five boroughs

Three later mosaics returned images at all nine [gap locations](CITY_PRIORITY.md). They add intermediate views for comparisons with 1996 and 2024. **All seven missing and three partial historical slots remain unresolved.** QN8492 accounts for two of the missing slots. I also inspected Inwood and Hunts Point to include Manhattan and the Bronx, plus one tile east of each of SI9591 and QN1491. The [receipts](../../research/citywide/intervening.json) cover 39 images and 12 metadata or terms responses.

## Sources and scope

I followed the [project register](../../research/expansion/sources.json) to the [NYC ArcGIS directory](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services?f=pjson). I checked its 46 services, the 48 results for the [existing catalog query](../../scripts/r1b_epochs.py) and 17 map or image services in a broader aerial search. These counts overlap. No service name or search result title identified a 1960–1995 layer. Those years remain open for independent flights, including [USGS EROS](https://doi.org/10.5066/F7610XKM).

For the private samples the URL pattern is `https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/{service}/MapServer/tile/16/{y}/{x}`. Coordinates use the [local grid](../../research/citywide/local.json). Only the following three layers were sampled.

| Item and service | Catalog capture description | Credit as listed |
|---|---|---|
| [2001–02](https://www.arcgis.com/home/item.html?id=e901064d06b747838ee082520dcae2ff) · `NYC_Orthos_2001_2` | 2001 citywide coverage and Manhattan flights, plus April 2002 plan/topography updates in Bronx, Brooklyn and Queens. No tile-level exposure assignment. | NYP DOS |
| [2006](https://www.arcgis.com/home/item.html?id=4469a5bba7fb42458f4b9c8064062965) · `NYC_Orthos_2006` | April outside Manhattan, June in Manhattan. | New York State Orthoimagery Program – 2006 |
| [2008](https://www.arcgis.com/home/item.html?id=4a5eb2107c7c479f83ba56e427b75781) · `NYC_Orthos_2008` | March 10–May 14 outside Manhattan, June in Manhattan. | New York State Orthoimagery Program – 2008 |

The service bounds in EPSG:3857, ordered west, south, east, north and rounded to meters, are `[-8274463,4935122,-8196093,5003890]` for 2001–02 and `[-8268383,4937245,-8203187,5001778]` for both later services. The 2006 item advertises a larger envelope than the actual service. Neither guarantees complete pixels. Both later catalog descriptions specify full true orthos in Manhattan and selective correction above six stories elsewhere. Avoid treating roof edges as ground footprints.

All three public items belong to `maps.nyc.data` and link [NYC.gov terms](https://www.nyc.gov/home/terms-of-use.page). Section IV reserves rights. No Creative Commons grant appears in these item terms. Each service reports `exportTilesAllowed=false`. Keep this comparison private, retain the listed credits and obtain separate rights review for reuse. The [2004 map service](https://www.arcgis.com/home/item.html?id=4de7fd9b3a1d47179407350de8265279) lacks an item license statement. I excluded its imagery even though a separate package links terms.

## What the intervening views show

I inspected the three layers side by side with the cached 1996 and 2024 windows where present. The six neighboring views cover only the new layers.

| Area | Comparison and limit |
|---|---|
| BK1501 | The tan opening persists in 2001–02. A long dark roof sits along its upper edge by 2006, while the southern end stays open in 2008. The 2024 frame shows more roofs. Check staged construction against permits. |
| QN0302 | Two angled grids meet above the central corridor throughout. A red strip below it is narrow in 2006 and larger in 2024. This cannot restore the 1951 seam. |
| QN1402 | South of the dark corridor, sparse plots in 2001–02 and pale patterned ground in 2006 contrast with a broad diagonal roadway and roof clusters in 2008. Seek dated road plans before assigning the change. |
| QN1403 | The diagonal cross street and close-set rows persist. The 2008 frame has much brighter roofs. Brightness cannot identify replacements. |
| QN1491 | The small loop near the bottom in 1996 gives way to a longer bent interior path in the new views. The east neighbor shows a second curving water edge. Strong tone changes obscure surface comparisons. |
| QN8492 | A long dark strip between pale clearings is visible on all three dates. The clearings are broken up in 2024. Seasonal vegetation confounds interpretation. |
| SI0301 | The central wooded patch and a small light feature along its upper side remain visible through 2008. Repeated roofs cross the patch in 2024. Check parcel continuity. |
| SI9591 | A T-shaped trace west of the pointed shoreline remains visible in all three views. The east neighbor contains a narrow continuation of land along its left edge. Neither the island name nor the pier’s condition follows from this comparison. |
| SI9593 | The upper-right pale strip and adjacent rectangular opening are distinct through 2008. Both are difficult to distinguish in 2024. Check vegetation before inferring removal. |
| BX0201 | Pale rectangles alternate with dark strips below the cross street. Several blocks remain internally divided in 2008. The 2001–02 view has pronounced color speckles. No parcel merger is established. |
| MN1203 | Rows 79–255 of 2001–02 are opaque white, covering 177 of 256 rows. Exclude them. The diagonal and fan of lines reappear in 2006 and 2008. The blank area cannot indicate physical change. |

## Replay

Run `python scripts/city_intervening.py /private/intervening` against the original unsynced cache. Add `--fetch` to attempt a private restoration. Changing catalog results or a changed terms page stop replay for review. The checks verify exact bytes and decode image content, including JPEG bodies served as generic binary data. All 39 tiles were opaque, including the white defect. The 38 remaining machine labels are **unchecked** because a clipping test cannot establish alignment or accuracy. No raw images, registration decisions or historical approvals are included.
