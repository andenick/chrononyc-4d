# 1950 census maps of Manhattan and Queens

**29 December 2026 UTC · Private R1 study · 18 sheets, 18 windows**

I inspected all four New York County sheets and all fourteen Queens sheets from the [National Archives collection](https://registry.opendata.aws/nara-1950-census/). The US Census Bureau maps are US government works. I used only geography and map references. The [catalog](../../research/citywide/census-index.json) retains its original access checks. This pass adds thirteen sheet inspections to the [five screened earlier](CITY_BLOCK_MAPS_NORTH.md).

## Replay

Use the [observations](../../research/citywide/sheets-north.json) in county and page order. Match each filename to its full URL under `counties` → `county_maps` in the catalog. I verified each response against the archive object size and each private copy against the recorded SHA-256 of the original JPEG. Read `box` as the left and top pixel offsets and square side in the unrotated scan. Each crop spans 1,200 × 1,200 native pixels. The maps have different north arrows and scales.

Open each `code` in the private block reader and compare the 1951 aerial with the crop. I examined the embedded images alongside the map details. Seventeen windows have complete 1951 tile coverage. For `QN8492` all sixteen tile requests returned 404. I inspected 1996 separately and left 1951 unresolved. [Aerial sources](../../research/citywide/block-sources.json) are [NYS DOS for 1951](https://www.arcgis.com/home/item.html?id=bca6c3f866f844b490925cc9c26d2e40) and [NYC for 1996](https://www.arcgis.com/home/item.html?id=bf7f000f52ad405bb49a55b578d7a2ee), cropped and resized under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## What the comparison supports

Fourteen local comparisons identify a shared place or feature. They do not register the two images. Four contextual comparisons cover Whitestone, Anderson Field, Far Rockaway and Breezy Point. Their junctions, curves or dates do not support a direct match. Census blocks describe geography. They cannot resolve roof outlines, heights, occupancy or construction dates.

At Union Square use the triangle beside 14th Street to orient the park. The 1950 office map is a June 1953 duplicate. In Astoria use the crossing beside orange 105 and hatched block 5. Check the referenced detail map before attributing boundaries to a particular parcel. At Lindenwood, tapered blocks on paper meet open strips in the 1951 image. A dated street opening record could test whether each mapped street was physically present.

## Offline citywide map register

From the checkout, use the private sheet and block work directories for `S` and `B`. The [audit](../../scripts/city_sheet_register.py) reads the original county JPEGs, review notes, study windows and pinned geographic index. It makes no network requests and opens no schedules or description scans.

```sh
python scripts/city_sheet_register.py "$S/maps" "$B/release/1950-districts.csv" "$S/release"
python -m pytest -q tests/test_sheet_register.py
```

- `1950-map-register.csv` contains one row per screened county sheet. The 41 distinct windows yield 30 local comparisons and 11 contextual ones. Forty use 1951. The remaining comparison uses 1996.
- `1950-finding-aid.csv` copies the original 10,844 district records. Only `county_map_access` changes to `county_maps_visually_screened`. That status applies to each county’s entire map set. No sheet is assigned to an individual district.
- Description access stays separate. 32 districts link to checked scans and 10,741 link to listings only. The 71 gaps include the conflict for 41-1695. Corrections remain in place for 31-1695 and 43-30. See the [original catalog notes](CITY_BLOCK_BRONX.md) for the printed evidence.
