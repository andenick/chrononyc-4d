# Historical evidence for two expansion areas

The strongest starting points are the **1930s redesign of Union Square** and the **change from weekday street to weekend public space at 33rd Street in Astoria**. A modern building footprint or a historical photo pin cannot establish what stood on a given parcel in a particular year. Keep these studies in private review.

The [source register](../../research/expansion/archives.json) contains 36 records checked on December 26, 2026. Its IDs appear below. The two study windows contain more than the park and the intersection. Sources from neighboring blocks are explicitly separated from evidence at the anchors.

## Union Square, Manhattan

Start with Parks property `M089`. The [National Park Service registration file](https://npgallery.nps.gov/AssetDetail/NRIS/97001678) (`hist-nps`, [nomination PDF](https://npgallery.nps.gov/GetAsset/302e65da-7340-4c19-afbc-8209c2d12b19), printed pp. 4–6) includes surrounding streets in the historic site. Keep the Parks polygon, historic site and broader study bounds as separate geometries.

| Time window | What the evidence supports | What to build or withhold |
| --- | --- | --- |
| 1815–1849 | The registration history records Union Place, the park plan of 1831, and an early oval with a fountain, gated fence, paths and planted rows. | Use Union Place, Bloomingdale Road and Bowery Road as period search terms. Require a contemporary plan before placing paths. Keep the early central fountain distinct from the James Fountain. |
| Around 1872–1882 | Northern end squared off, fence removed and pavilion established. The 1882 Labor Day parade used the surrounding streets. | Version the pavilion and plaza separately. Use `hist-west1874` to investigate the west frontage. Preserve the parade as a dated event with no inferred route or crowd density. |
| 1890–1917 | Perimeter records at 15th Street, Washington statue, James Fountain and Lafayette statue. | Check `hist-east1890`, `hist-broadway`, `hist-washington`, `hist-fountain`, `hist-lafayette`. The 1917 view concerns a specific event. Do not bake temporary decorations into a permanent asset. |
| 1924–1930 | Two 1924 street-view records provide leads for comparison with the 1924 aerial. Other records identify specific block faces. | Pair `hist-south1924` and `hist-west1924` with the original aerial. Separate `hist-west1928` and `hist-east1928` into individual views before attempting facade matches. The Liberty Pole installation spans 1924–26 in the nomination. |
| 1931–1936 | NPS places Washington and Lincoln relocations within this interval and Lafayette in the mid-1930s. It describes a higher park grade over a concourse and a new north bandstand in 1935–36. | Keep one identity and distinct placements per sculpture. Suppress positions during uncertainty, or present alternative scenarios for review. Check `hist-park1931`, `hist-klein`, `hist-east1933` and `hist-abbott`. The [1936 Abbott manifest](https://api-collections.nypl.org/manifests/975368d0-c553-012f-bf7c-58d385a7bc34) is the first candidate for rights review. Do not back-project modern terrain across the grade change. |
| After 1936 | `hist-undated` has an approximate 1870–1980 range in the NYPL catalog despite a 1945 index lead. NPS records rehabilitation during 1987–93. | Hold the undated image out of year-specific overlays. Model documented restoration separately from a relocation. |
| 1976 onward | [GrowNYC](https://grownyc.org/locations/union-square-greenmarket/) (`hist-market`) traces the Greenmarket to 1976. Its current schedule lists Monday, Wednesday, Friday and Saturday with holiday exceptions. The 1997 nomination mentions Wednesday and Saturday. | Represent local-time market sessions and closures by season. Do not infer uninterrupted recurrence or identical stall placement over five decades. |

**Asset check.** The NPS history distinguishes the Washington traffic island from its later south-edge placement and the Lincoln southwest island from the later north end. A modern monument inventory can include features outside the historical site and a single work may have successive locations. Resolve identity, structure, foundation and observed placement before adding a point to the timeline. Every sculpture, pole, fountain and nonhabitable plinth must retain zero shader windows. If the production taxonomy cannot describe the object, keep it as review evidence.

## Astoria, Queens

The target is **33 ST × 31 AVE**, centered at longitude −73.921881438, latitude 40.763582639. [NYPL 1070-E7](https://api-collections.nypl.org/manifests/18d9d0d0-c556-012f-3371-58d385a7bc34) (`hist-crossing`) is a 1927 Percy Loomis Sperr record titled *Queens: 33rd Street - 31st Avenue*. NYPL lists Presbyterian churches as a subject and holds or manages copyright. The catalog supports a research lead at this crossing. It does not locate a camera, prove a building footprint or license image extraction. Retain a citation only.

### Resolve four street faces before linking addresses

These are modern address ranges from [NYC Street Centerline](https://data.cityofnewyork.us/d/inkn-q76z) filtered to borough code 4. Left and right follow the recorded line direction. Preserve the hyphen, leading zeroes and original printed address in separate fields. The ranges are potential address slots. They do not establish a doorway or the historical house number.

| Segment | Street | Left range | Right range | Role |
| --- | --- | --- | --- | --- |
| 9130 | 31 AVE | 33-001 to 33-099 | 33-000 to 33-098 | Eastward, toward 34th |
| 9131 | 31 AVE | 32-001 to 32-099 | 32-000 to 32-098 | From 32nd to the crossing |
| 24511 | 33 ST | 31-001 to 31-099 | 31-000 to 31-098 | Southwest toward Broadway |
| 190748 | 33 ST | 30-001 to 30-099 | 30-000 to 30-098 | Northeast of the crossing |

The [31st Street and 31st Avenue record](https://api-collections.nypl.org/manifests/117c0080-c556-012f-fe4e-58d385a7bc34) (`hist-west`) is a separate intersection. The NYPL range is approximately 1870–1980. OldNYC's machine transcription suggests a 1931 view and an older street name. Neither becomes a verified date or a 33rd Street alias. The 30th Drive references `hist-drive` and `hist-drivepair` are outside the target crossing. `hist-east` covers 36th Street with a questionable 1927 date. No historical Queens renaming equivalence has been accepted.

A production crosswalk needs borough, jurisdiction, original street and suffix, cross street, block face, hyphenated address components, side, parity, bounded date interval, and underlying evidence. The current integer-only lookup in `historic_address_crosswalk.py` cannot safely encode this distinction. Add a separate Queens path with negative tests for 31st Street versus 31st Avenue, reversed components, repeated numbers across boroughs and dates outside an alias interval. Resolve historical tax-lot lineage separately. Unmatched and competing candidates remain in review regardless of a high numeric score.

### Street design and use

| Observation | Evidence | Representation |
| --- | --- | --- |
| 2020 authorization and 2022 intervention | The [organizer chronology](https://www.31staveopenstreet.org/reimagining-31st-ave) (`hist-neighbors`) places weekend activity between 33rd and 35th. The 2022 curb change was at **34th**. | Distinguish volunteer programming and public works. Retain a separate 34th Street feature. |
| June 2024 proposal | [NYC DOT CB1 presentation](https://www.nyc.gov/html/dot/downloads/pdf/31-ave-vernon-blvd-51-st-jun2024.pdf) (`hist-dotplan`), slides 25, 27 and 30. The 31st–33rd gateway and 33rd–35th shared street differ. Slide 30 describes weekend hours of noon to 8 p.m. | Split at the 33rd Street node. Keep proposed chicanes out of the observed layer. Store hours as a 2024 observation with local timezone. |
| July 3, 2025 announcement | [DOT phase one completion](https://www.nyc.gov/html/dot/html/pr2025/nyc-dot-celebrates-transformation-of-astorias-31st-avenue.shtml) (`hist-dotbuilt`) confirms the shared segment, granite blocks, seating, planters and painted extensions. | Separate permanent circulation and pavement changes from seasonal barriers, tables and chairs. The project-wide 26,000+ square feet cannot be assigned to this corner. Require a dated as-built drawing or surveyed controls for individual objects. |
| 2026 operations | [31st Ave Open Street Collective](https://www.31staveopenstreet.org/) (`hist-collective`) describes weekends from April to December. | Check effective DOT permit dates, cancellations and hours before displaying an active closure. A 2024 schedule does not establish 2026 hours. |

The [Queens Topographical Bureau](https://www.queensbp.nyc.gov/topography/) (`hist-bureau`) handles house numbers. The [Greater Astoria Historical Society](https://astorialic.org/collections/) (`hist-gahs`) lists maps, newspapers and photographs. Prioritize dated street-number diagrams and atlases keyed to the four segments. [Queens Public Library](https://digitalarchives.queenslibrary.org/) (`hist-qpl`) returned HTTP 403 here. It remains a lead. No institution has been contacted.

## Registration and release checks

1. **Locate by coverage.** The [USGS historical quadrangle index](https://www.usgs.gov/tools/topoview) returns *Brooklyn* for Union Square (`hist-u1889`, `hist-u1947`, `hist-u1995`), and *Harlem* or *Central Park* for Astoria (`hist-q1897`, `hist-q1947`, `hist-q1995`). The National Map API catalog bounds for all six contain the corresponding study area. A sheet name can point to another borough. Use these regional sheets to compare corridors. Even 0.25 mm at 1:24,000 represents 6 m on the ground.
2. **Record the source version.** Preserve provider, identifier, page or canvas, creation and publication date ranges, edition and corrections, footprint, rights statement, acquisition date and original CRS. Use [OldNYC](https://www.oldnyc.org/about.html) (`hist-oldnyc`) to discover candidates only. Resolve IDs to NYPL IIIF metadata. All 20 indexed manifests responded. No photos were downloaded. Seventeen state NYPL holds or manages rights, two give inconclusive findings, and the Abbott record gives a US public-domain assessment. All exports remain disabled. The Sanborn 1931 raster rollover on 2027-01-01 does not clear a 1931 photograph.
3. **Obtain controls only from authorized material.** For each permitted plan, preserve its scale and georeferencing. Fit the simplest suitable transform to stable, distributed controls. Keep a spatially independent check set and report control IDs, pixel size, CRS, median and worst residual in metres. For a photo, solve viewpoint against dated 3D points separately. A photo pin, moved statue, canopy edge or temporary kiosk must never serve as fixed ground control.
4. **Resolve claims before assets.** Distinguish observed, cataloged, proposed and inferred states. Record which facts remain disputed. Require an independent spatial check and dated corroboration before converting an item to an asset. A conflict stays visible in review. No DORIS acquisition, automated image processing, publication, outreach or Drive transfer is part of this index.
