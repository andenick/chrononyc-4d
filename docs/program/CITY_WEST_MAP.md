# Western New York City before 1924

## Five adjoining 15-minute sheets

I inspected the USGS sheet titles, marginal survey and edition credits, coordinate labels and adjoining coastlines. All are historical USGS topographic maps at 1:62,500, public domain in the United States. Credit the U.S. Geological Survey and retain the marginal survey credits. Use these scans for private comparison. No historical geometry or public export is approved.

The [USGS New Jersey catalog](https://prd-tnm.s3.amazonaws.com/?list-type=2&prefix=StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/) indexes cross-state sheets under NJ. Coordinates give nominal west, south, east and north in decimal degrees. The edition identifies the printed sheet. The survey years can differ considerably.

| Original GeoPDF | Edition | Survey | W, S, E, N | Windows intersected |
| --- | --- | --- | --- | ---: |
| [Paterson 255300](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_Paterson_255300_1898_62500_geo.pdf) | Dec 1898 | 1887, 1889, 1897 | −74.25, 40.75, −74, 41 | 1 |
| [Staten Island 255388](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_Staten%20Island_255388_1898_62500_geo.pdf) | Dec 1898 | 1888–89, 1897 | −74.25, 40.5, −74, 40.75 | 38 |
| [Plainfield 255322](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_Plainfield_255322_1898_62500_geo.pdf) | Sep 1898 | 1887 | −74.5, 40.5, −74.25, 40.75 | 0 |
| [Sandy Hook 255365](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_Sandy%20Hook_255365_1901_62500_geo.pdf) | Apr 1901 | 1884 | −74.25, 40.25, −74, 40.5 | 0 |
| [New Brunswick 472522](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NJ/62500/NJ_New%20Brunswick_472522_1901_62500_geo.pdf) | Apr 1901 | 1884–85 | −74.5, 40.25, −74.25, 40.5 | 0 |

New Brunswick 472522 bears an October 1902 museum stamp. Four other copies cataloged as 1901 carry explicit later reprint dates and were excluded. These are 472521 (1905), 255295 (1909), 255296 (1913) and 255297 (1920). The [Staten Island control record](CITY_1898.md) documents additional harbor comparisons and uncertainty.

## What the joins reveal

* **Hudson.** Paterson’s southeast corner shows Manhattan street blocks ending at a comb of piers across the Hudson from rail approaches on the New Jersey side. MN0401 crosses 74°W into the neighboring Harlem sheet. Check street continuations independently of the shoreline. A displaced pier may reflect a different survey, changed waterfront or generalized drawing.
* **Lower harbor.** BK0601, BK0703 and MN0201 cross the eastern limit of Staten Island into Brooklyn. Each of these three windows and MN0401 has about 71.1% of its nominal longitude span on the western sheet. Retain the eastern sheet’s separate attribution and date when comparing a window across a join.
* **Tottenville.** The Staten Island engraving continues beyond its southwest border around Ward Point. Plainfield’s southeast corner shows a gridded shore opposite Perth Amboy and a dashed interstate boundary in the channel. New Brunswick’s northeast corner labels Ward Pt. and Great Beds light. Sandy Hook’s northwest corner shows a narrow shoreline and short street fragments above the bay. The drawn overflow and repeated labels cannot supply independent control. Compare roads, marsh hatching and dated shoreline surveys before any boundary fit.

To reproduce the window counts, intersect each rectangle in the table with each of the 270 `windows[].bounds` in [frame-sources.json](../../research/citywide/frame-sources.json). Require positive width and height. The westernmost sample edge is −74.240112305° and the southernmost 40.50962285°. Three sheets therefore cover territory outside this sample, including parts of Staten Island. These counts are a geographic screen only. Use each GeoPDF’s own polyconic transform and map border for extraction, then test its alignment against independent dated features.

## Private input checksums

Run `sha256sum 255300.pdf 255388.pdf 255322.pdf 255365.pdf 472522.pdf` in the private sources directory.

```text
449509ad52522e959cd7165b4fe0887327d83d3f17f2171e158bf36cfa9b505c  255300.pdf
94503180288ff2152bb01394cc7fff965c2f387cb3412c43c3d8c1a95bce8248  255388.pdf
22c796189a29677c02f064a308bf77b6272ab5c4d8eda036b9b54fc68b238a92  255322.pdf
465e3af9cb03ac794ab549d36b2edf67898da103a8d2b706cd582c35528300f9  255365.pdf
1855b0c831f5626c476a5d53683bc2c3341927021776c786191eded1dbcb3fb0  472522.pdf
```
