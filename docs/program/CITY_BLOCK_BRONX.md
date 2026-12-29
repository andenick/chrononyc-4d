# Charlotte Street in the 1950 census maps

**A second historical source places a dwelling at 1519 Charlotte Street.** The Census Bureau used this address to split enumeration districts 3-823 and 3-824. Both descriptions name 1519. [The 1920 journal account](CITY_CHARLOTTE.md) had described a five-story brick tenement there. The two sources support address use on the same frontage at separate dates. They do not establish continuous occupancy, survival of the same building, its outline or its height in 1950. No new geometry is approved.

## Evidence on the printed pages

Read [Bronx sheet 4 of 7](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263d.jpg) at native 8415 × 7492. The southeast edge of Crotona Park and the curved road junction are within x 5250–5860, y 3400–4010, measured from the upper left. The north arrow leans left. The bottom-right legend gives prefix 3, orange enumeration boundaries and blue tract numbers. It identifies a duplicate of a 1950 office map. The date of copying is blank. Diagonal hatching across the Charlotte blocks accompanies references to other maps. It cannot supply boundaries between buildings.

The [1950 census descriptions](https://www.archives.gov/developer/1950-census) for Bronx, supervisory district 24, give the street names hidden by the markings. I read the printed scans, with the state index used to identify relevant leaves. In this run the printed page is one less than the image suffix. Census block numbers and city tax blocks follow different numbering systems.

| Printed page | Visual reading and scope |
|---|---|
| [268](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0269.jpg) | ED 3-804 lists Crotona Park East and South as boundaries of tract 163. This ties the orange 804 in the open park to the direction of the bend. |
| [269](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0270.jpg) | ED 3-808 places Suburban Place between Boston Road and Crotona Park East on the next block east. |
| [271](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0272.jpg) | ED 3-815 uses Charlotte as a boundary between Minford and Seabury places. This is a different segment. |
| [273](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0274.jpg) | ED 3-821 lists East 170th, Charlotte, Jennings and Wilkins. Its block 10 is on the far side of East 170th from the tested frontage. |
| [274](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0275.jpg) | On tract 153 block 9, ED 3-822 includes 1509 and reaches East 170th. ED 3-823 includes 1519 and excludes 1509. ED 3-824 runs from Boston Road to the split excluding 1519. See x 1160–2710, y 795–1490. The same page uses 1458 and 1470 on Wilkins. It does not separately list 1521 or 1523. |
| [275](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0276.jpg) | In block 3 the boundary between EDs 3-825 and 3-826 uses 1524 Charlotte and 860 East 172nd. The even-numbered frontage provides a check against reading the wrong row. |
| [276](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0277.jpg) | ED 3-828 places block 2 between Crotona Park East, Suburban, Boston and Charlotte. The two parts of block 4 use 1502 Crotona Park East and 1505 Boston Road. Do not transfer the 1950 description to [the later construction record](R1C_BX.md) at 1505. |
| [277](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0003/New_York-0003_0278.jpg) | ED 3-833 gives Boston, Wilkins, East 170th and Stebbins as the boundaries of block 8, west of the tested row. |

## App comparison and falsification test

I inspected the [four matched browser strips](../../research/citywide/phase-views.json) for 1924, 1951, 1996 and 2024. To replay, open the full Survey reader at `#charlotte_st/1951/plan/dated`, then choose 3D and change years. In the earlier views, bands of repeated roof breaks extend south from the bend. The 1951 image shows a pronounced dark inner curve. Even with 16 raised candidates in 1951 versus six in 1924, the volume filters miss the row at the lower edge. In the later two views smaller individual roofs are separated by visible ground. The 119 and 123 raised candidates include several houses across old frontage lines.

The prior [station baseline](../../research/r1/tenth/pilots/results.json) projects to (670.0,936.9) at the south end and (529.9,493.8) near Boston Road in the 896 px window. On that baseline the nominal 340–380 ft lot, 100 ft toward the west side, has center (564.4,715.0). The area intersects no dated outline in 1924 or 1951. In 1996 and 2024 its overlaps with current BINs 2086725 and 2109859 are 24.5% and 9.0% of the hypothesized lot area. I used the window coordinates scaled by 896/10000, with only register entries starting before the comparison year and retired entries also ending after it. A shared street number cannot authorize repurposing these later volumes.

To test the 1950 sheet against the 1951 aerial, I picked three approximate road-center intersections on the park edge. I left Boston Road and three farther junctions out of the fit. The picks are visual estimates on generalized lines. Shadows obscure several intersection centers. The last three names are hypotheses based on neighborhood topology.

| Junction | Native sheet x,y | 1951 x,y | Offset in metres |
|---|---|---|---:|
| Crotona Park East at Wilkins, fit | 5334.5,3781.5 | 126,519 | 5.2 |
| Crotona Park East at Charlotte, fit | 5426.5,3619 | 476,220 | 10.8 |
| Crotona Park East at Suburban, fit | 5565,3533.5 | 823,187 | 6.0 |
| Boston at Wilkins | 5434.5,3790 | 325,600 | 6.8 |
| Boston at Charlotte | 5488.5,3697 | 531,464 | 2.0 |
| Boston at Suburban | 5617.5,3614.5 | 864,436 | 19.2 |
| East 170th at Charlotte | 5667.5,3903.5 | 689,952 | 49.8 |
| East 170th at Wilkins | 5597.5,3952 | 508,1004 | 44.5 |
| East 172nd at Seabury | 5679,3745.5 | 803,700 | 42.4 |

Coordinates continue beyond the pilot frame. For the southern checks, assemble [NYC OTI / NYS DOS 1951 tiles](https://www.arcgis.com/home/item.html?id=bca6c3f866f844b490925cc9c26d2e40) at zoom 18, columns 77264–77266 and rows 98443–98445. The resulting 768 px square starts at (347,465) in pilot coordinates. BX0303 supplies the extension from y 721. Compare the same area in [NYC OTI 1924](https://www.arcgis.com/home/item.html?id=afbb5db6b3fd494384357923e6c72622), where the lighter transverse opening and angular junction south of the long rows are visible. Aerials cropped for private inspection under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Reproduce with complex positions x + iy, positive y down. Least squares on the first three pairs gives a scale of 2.294759, rotation +21.923883 degrees and translation (−7987.1814,−12112.8413). Multiply residual distances by 404.819/896. The six withheld junctions have RMS error **33.4 m**. Using the approximate scale bar of 400 scan pixels per 1,200 ft instead gives scale 2.024. Retaining the rotation and refitting only the translation between the three means reduces the withheld RMS error to **17.6 m**, but raises the fitted RMS from 7.7 to 18.8 m. Both errors exceed a nominal 40 ft frontage. A fit using the first six points still misses the final three by 43.6 m RMS. The near coincidence at Boston and Charlotte cannot justify using this map to position a wall.

**Next check.** Seek a dated block plan or assessment with setbacks on both sides of 1519, and a separate address history tying that door to the lot. Retain the 1950 reference as a boundary and address witness. Do not infer residents, occupancy sequences, causes of building loss or exact construction dates. Follow the [community review packet](../ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md).

## Source receipts and wider search

The [NARA dataset](https://registry.opendata.aws/nara-1950-census/) is listed as US Government work. See the [federal explanation of map symbols](https://1950census.archives.gov/howto/ed-maps.html). No schedules of named people were accessed. The descriptions and map form one federal source family. I inspected all seven Bronx map images for coverage and enlarged the fourth at the pilot. Below, a–g refer to suffixes of `16-a2-002-04263` in [the New York list](https://nara-1950-census.s3.amazonaws.com/?list-type=2&prefix=1950census-maps/New_York/). The eight additional rows identify the description images linked above. SHA-256 values refer to the original JPEG responses on 2026-12-29 UTC.

| File | Visible cue | SHA-256 |
|---|---|---|
| a.jpg | [Pelham Bay Park, City Island and Hart Island](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263a.jpg) | `e4282a13eb74e73a3a72869f9c7f78fd56978f7264a23e84909143623a28d013` |
| b.jpg | [Northeast city boundary and park edge](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263b.jpg) | `e7ff4f255b96b9781ae860f4a8e01c72997eedb5bad9e7a8cfe39d1a610d1f01` |
| c.jpg | [Van Cortlandt Park and Jerome Park Reservoir](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263c.jpg) | `a606e9a5ae885130966651d715b9741f633546174ec0027aa4df7d724d1132d6` |
| d.jpg | [Crotona Park and the Charlotte blocks](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263d.jpg) | `6e6d28dd77f020e4cde28f8427ef8e6c01aa6b6e14b9d025ce6a5143b9dc245e` |
| e.jpg | [East Bronx grid and cemetery boundaries](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263e.jpg) | `7a8e64209615b71306679c398a05eb5ca83c0aa23e18a96bb0a04a95d300e5a6` |
| f.jpg | [Ferry Point and the East River](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263f.jpg) | `b682b437b3316ce81194850352b795a463f2e03a7ba327fb0b3cb3862e69d7e9` |
| g.jpg | [South Bronx shore and the Brother Islands](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Bronx/16-a2-002-04263g.jpg) | `323c6bb24315a1431bc7f755e3f54922a6c0dc30a47e8fc61717edf9d6552ca9` |
| 0269 | Printed p. 268 | `4eb325fa3b4df8eea90d9ef1b45082bbeae042c29b9b108add97b0c0041e01c3` |
| 0270 | Printed p. 269 | `a18b9572d786ee745217675e00b70df3acfccc21e21efa01d13cb52146d678f1` |
| 0272 | Printed p. 271 | `f238483762dee9b60154740df02f425177b3fb8f8eebb1ee3a047d443c37e2e4` |
| 0274 | Printed p. 273 | `41f3899db46eef052f048dca3e76f07c013661c387f1458499d96bf8320ab533` |
| 0275 | Printed p. 274 | `936c0327ad644fff62c15e825510c4416b022b6e9d388dba8482ec2c7f8e4a97` |
| 0276 | Printed p. 275 | `3a59751b87e99635a6fd948ea78b9e39b568e2831644f0f3b8468c88cbca06ea` |
| 0277 | Printed p. 276 | `ef0eda11594a9b7b37939dccee82d770f9a370ab2c1edd46ac67ebb2820162c1` |
| 0278 | Printed p. 277 | `11528811a3be8a8d038b51941ad6ebcd7099d37cce2053dd48a2b7af3b50a008` |


The [New York index](https://nara-1950-census.s3.amazonaws.com/metadata/json/ny.json) has SHA-256 `0019260f3aa1f6d194f50e0b38a00f7341d01cf7212195ccec7e1edf40c0a044`. Its Bronx image strings omit a separator before the filename. Verify the actual key in the corresponding map or [description listing](https://nara-1950-census.s3.amazonaws.com/?list-type=2&prefix=1950census-descriptions/New_York/New_York-0003/) before fetching. The index is a finding aid. Descriptions apply to their stated district, and a county-level map list does not identify which sheet covers an address.

The [audited citywide index](../../research/citywide/census-index.json) counts district IDs in the five county entries, then counts distinct linked sheets after checking the object listings and the two cross-county assignments below. Missing links are excluded from scan counts. Each sheet may cover several districts.

| County | District IDs | Unassigned IDs | Distinct description scans | County maps |
|---|---:|---:|---:|---:|
| Bronx | 2,105 | 7 | 708 | 7 |
| Kings | 3,811 | 20 | 1,273 | 9 |
| New York | 2,445 | 13 | 729 | 4 |
| Queens | 2,193 | 31 | 764 | 14 |
| Richmond | 290 | 0 | 126 | 7 |
| **Total** | **10,844** | **71** | **3,600** | **41** |

## Additional block-reader check

In the [four-date block reader](../../scripts/qa_city_blocks.py), inspect the 2× detail along the row and compare the two 3D panels. The Charlotte trial held out the reported start year 1908. It changed the displayed counts from 6 to 3 in 1924, 16 to 13 in 1951, 119 to 116 in 1996 and 123 to 120 in 2024. The three affected features clustered at the left edge. Neither the original filter nor this removal revealed the missing row. Omitting a different set of present-day records cannot supply omitted historical footprints. Keep the school and corner checks separate.

This visual check used the draft four-date comparison strips, in date order, with SHA-256 values below. Recheck the corresponding final views if the rendered regions change.

```
1924  67e5363cf34fad2496bf0f7e390111e60e7d69f2da332ece0b5ca23cbbad2b63
1951  8ba2d2ce31820efd4a6c3beefeb9f7632cb8666378cce9746fd995dbb059f6a8
1996  fb77abb9fe94d5b4394fb6e82b0aa50e196622511e6340d7030b1372ab06b4c4
2024  f95ceed6a9cc29e2bc579cc50ec108695f780e79ab4cecef468dc1d675cf8fd9
```

## Reproduce the citywide finding aid

Use a private, unsynced directory outside the checkout. The first command downloads the NY state metadata and seven XML listing pages from NARA only when missing. The second uses the same cache offline. Neither fetches scans or census schedules.

```sh
cache="$HOME/chrononyc-private/1950"
python scripts/city_census_index.py "$cache" "$cache/1950-districts.csv" --fetch-index
python scripts/city_census_index.py "$cache" "$cache/1950-districts.csv"
```

The [builder](../../scripts/city_census_index.py) pins the state JSON, validates the listing prefixes and pagination, checks the exact key of each linked image and compares the CSV digest with the stored summary before writing. On a source change, preserve the old cache for review. A missing or changed source is no basis for inferring a new assignment.

Import the CSV as UTF-8, with all columns read as text. Each row describes one enumeration district.

- `source_id` is the project key `NY-1950-` followed by the exact NARA `ed`. Preserve suffixes such as A and B. `county` follows the NY index, and `borough` supplies the city name.
- `index_description_file` preserves the original basename, including erroneous links. Use `description_url` for retrieval. The `assignment` column records 10,771 index associations, two printed corrections, 70 absent references and one printed conflict. All 71 unresolved rows have blank URLs.
- `county_map_files` is a space-separated list of filenames. Append each to `county_map_directory` to obtain its HTTPS URL. The JSON also gives all 41 URLs. The file list repeats for every district in a county. Select a map by inspecting its coverage.
- `description_access` and `county_map_access` distinguish `listed_only` from `scan_verified`. The latter records successful JPEG retrieval and visual inspection of the sheet during this review. The JSON records SHA-256 by filename for seven Bronx maps and eleven description scans. Those eleven scans serve 32 linked districts. Visual review did **not** verify every line or district assignment on those pages. The remaining 10,741 linked rows have listing evidence only. Unresolved rows show `unassigned`.

### Printed checks on conflicting assignments

- **31-1695** points to a Queens image in the state index. [New York page 499](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0031/New_York-0031_0505.jpg) prints 31-1695 in the middle, between 31-1694 and 31-1696. It identifies Manhattan and the block between West 174th and West 173rd, Amsterdam and Audubon. The CSV links to this page.
- **41-1695** has no image in the index. [Queens page 586](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0041/New_York-0041_0592.jpg) shows 41-1693 and 41-1694 above a third line actually printed **31-1695**. The county header reads Queens 41 and the third entry names Queens. This contradicts the printed number. Leave the link blank pending independent evidence.
- **43-30** points to a file with prefix 0047. [Richmond page 10](https://nara-1950-census.s3.amazonaws.com/1950census-descriptions/New_York/New_York-0043/New_York-0043_0010.jpg) prints 43-30 beneath 43-28 and 43-29 and identifies tract 91 in Richmond. The CSV links to the printed match.

The catalog contains geographic identifiers and source references only. Exclude population schedules and personal information. These corrections affect the private finding aid only. They neither amend NARA records nor approve any building or app reconstruction.
