# Flushing Municipal Lot 1 · QN0707

**Review status remains open.** A second-level parking deck is documented here in 2010. Its perimeter, elevation and sequence of partial removals remain unresolved. Aerial projection is a way to compare the photographs against one candidate surface.

## Identify the right structure

The orange L lies at the east edge of the north-up sample, on the **west** side of the larger municipal lot near 138th Street. The [NYC City Planning Commission report C 100208 ZSQ](https://www.nyc.gov/assets/planning/download/pdf/about/cpc/100208.pdf) of June 23, 2010, p. 3, describes 1,101 parking spaces and a second-level deck on the western half. Page 10 dates operation of the lot to 1954. It gives no construction date for this deck. The proposed 1,600-space cellar garage on that page belongs to a separate redevelopment proposal.

The [retired footprint](https://data.cityofnewyork.us/resource/ipkp-snf6.json?doitt_id=378582) has DOITT ID **378582**, BIN **4112479**, BBL **4049780025** and reported roof height **5 ft** (1.52 m). Its 1954 and 2022 year fields are register attributes. The QN0707 sample clips a sliver of the east edge. Intersect the staged retired polygon with the sample bounds in WGS84, then measure both geometries in EPSG:2263. About 109,258 of 109,982 square feet fall inside, or 99.34%. This measures sample coverage only.

## Check change by BIN

| DOB record | What it can show |
| --- | --- |
| [420649490](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=420649490&%24select=job__,pre__filing_date,job_description), prefiled Oct 31, 2013 | Ramp changes, stairs and partial removal. Descriptions may reflect later revisions. |
| [420953819](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=420953819&%24select=job__,pre__filing_date,job_description), Mar 3, 2014 | Application describes attended parking on the first floor and roof. |
| [420651789](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=420651789&%24select=job__,pre__filing_date,job_description), Jun 26, 2014 | Subdivision into lots 25 and 40 and reduction in garage size on lot 25. |
| [421791234](https://data.cityofnewyork.us/resource/ic3t-wcy2.json?bin__=4112479&job__=421791234&%24select=job__,pre__filing_date,job_description), Aug 27, 2021 | Full demolition filing. [Permit rows by BIN](https://data.cityofnewyork.us/resource/ipu4-2q9a.json?bin__=4112479&%24select=bin__,house__,street_name,job_type,issuance_date,job__) include Nov 8 and Dec 10, 2021. Issuance cannot date completed work. |

## Final visual check

I compared all 14 aerial, plan and tilted views in `QN0707-old.jpg` and `QN0707-new.jpg`, including a direct check of `QN0707-2012-before.jpg` against `QN0707-2012.jpg`. The change affects only the tilted surface of 378582. In 2012 the solid orange L hides parallel parking rows. Switching to the reviewed view reveals those rows beside the same neighboring white roof and shadow. Both the aerial and orange plan overlay stay unchanged.

| Samples | Observation and limit |
| --- | --- |
| 1924, 1951, 1996 | Fine-grained blocks occupy this corner in the early frames. In 1996 the large pale area has few clear marks and the model still shows a solid orange cap. |
| 2001–02, 2006, 2008, 2010, 2012, 2014, 2016 | Each tilted view preserves the visible rows. Projection onto the reported height cannot distinguish ground parking from elevated stalls or prove the entire L survived alterations. |
| 2018, 2020 | A shadow reaches the right edge of the parking area in 2018. A smoother pale rectangle dominates in 2020. The solid orange cap obscures these changes in both tilted views. Its perimeter remains suspect. |
| 2022, 2024 | The register filter drops the shape. Mottled ground in 2022 and renewed rows in 2024 remain visible in tilt. These images cannot date demolition or establish whether the original deck persisted. |

For each of the seven projected dates, compare the decoded RGB images `QN0707-YYYY-before.jpg` and `QN0707-YYYY.jpg` using Pillow's `ImageChops.difference(a, b).getbbox()`. All seven yielded `(847, 175, 929, 241)` in the 960 × 320 screenshots, wholly inside the tilted panel. This bounds visible pixel changes including JPEG effects. Resolve the perimeter with dated demolition drawings or a surveyed ramp edge before historical acceptance.

## Controls

The independent draft review covered all 28 biennial 2010–22 strips for QN0707 and three controls against `research/citywide/phases-controls.txt`. SI0291 keeps the diagonal crossing flat beside eight raised candidates. BK1091 retains the pitch and paths as imagery with zero candidate shapes. At MN0902, the two curved bands warrant a plan reference only in 2012 and 2014. The revised MN0902 sheet shows 86 outlines and 84 volumes for each, with the connector withheld. The two wings appear in plan and stay flat in tilt.
