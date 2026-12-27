# R1 image coverage and conflicting addresses

**Separate BIN 3029669 from the Brooklyn core.** Keep the observation for a separate Empire Boulevard study. The remaining 1,390 subjects need expanded imagery before an area-wide visual review. These are proposed acquisition bounds only. The historical matches remain unverified and public delivery stays held.

## Why 35 Washington Avenue appears

[NYC Open Data observations](../../research/r1/outliers/nyc.json) preserve retrieval timestamps, query URLs, response hashes and selected fields. BUILDING 5zhs-2jue returns BIN 3029669, DOITT ID 495867 and base and PLUTO lot 3011830051. Its geometry matches the current minimap exactly. PLUTO 64uk-42ks labels this lot **35 Washington Avenue**, class U5, land use 7. Both datasets report 1913. AddressPoint uf93-f8nk puts **35 Empire Boulevard** inside the same footprint. Preserve both observations with source and scope. The residential tenement grammar is unsupported.

The [pilot configuration](../../src/chrononyc/dual_slice_pipeline.py) promotes block 1183 as a showcase. The [builder](../../scripts/build_dual_slice_tilesets.py) applies the 40.6705 southern cutoff only to lot 3011830001. Lot 51 therefore survives as rank 21 despite its 1,253 m sort distance. The [original coverage audit](../../research/r1/outliers/exceptions.csv) needs another 752.24 m south and 357.50 m east to include this structure. This is a selection problem. Moving the footprint would break the city match.

Reject an address-only merge with **35 Washington Street** in Brooklyn, BIN 3388012, or **35 Eastern Parkway**, BIN 3029351 on block 1172. Quarantine by area and exact UID `bldg_bk_b1183_3029669` across mesh, marker, inspector and dependent details. Retain the raw evidence, lot aliases and date uncertainty.

## Other pilot exceptions

The [identity ledger](../../research/r1/outliers/identity.csv) reconciles all 39 BX and BK edge or outside structures. All 39 city polygons matched at zero coordinate tolerance, across 36 PLUTO lots. Keep BIN, DOITT ID and geometry together. Preserve base and PLUTO lot numbers separately, especially BINs 2118406 and 3029639. The audit checks the same BIN's address points only. It normalizes common street suffixes and reports the best character similarity and nearest point-to-polygon distance. No score triggers a join. There are 31 normalized agreements, six disagreements and two absent point matches.

| BIN | Conflict | Decision |
| --- | --- | --- |
| 2010491, 2127572 | Shared 1357 Southern Boulevard lot. The first has 1363 Southern Boulevard and 910 Jennings Street, the second no returned point. | Keep separate. Do not transfer either entrance or assume 1912 for the undated second structure. |
| 2117970 | No returned AddressPoint for 1330 Bristow Street. | Keep the lot label qualified. |
| 3029627 | 364 versus 362 Lincoln Place, similarity 0.929. | Even a high score can select the wrong house number. |
| 3341924, 3029625 | Shared lot 338 Lincoln Place. The first point says 350, the second 338. | Preserve the two BINs and label by point source. |
| 3324439, 3324440 | Shared 159 Eastern Parkway lot. The first point says 386 Lincoln Place. | Preserve separate frontage hypotheses. |
| 3029667 | PLUTO 186 Eastern Parkway, point 200 Eastern Parkway. Two [historic rows](../../research/r1/outliers/history.json) with the same BIN carry 1900–2001. | Review individual museum components and dated plans. A reused identifier cannot establish demolition of the entire complex. |
| 3029639 | 856 Washington Avenue, 1928 BUILDING versus 2017 PLUTO. | Hold continuous history. Check redevelopment, alterations and tax-lot change. |
| 2088309, 3029628 | 902 Jennings Street 2019 versus 2018. Turner Towers reports 1926 in both sources versus 1927 in the app. | Distinguish completion, opening and survey dates. Keep Turner Towers in the expanded review. |

### Image observations

[NYC OTI receipts](../../research/r1/outliers/oti.json) identify original zoom 18 aerial tiles, SHA-256, year and centroid in pixels from each tile's upper left. Negative or greater-than-256 values indicate an adjacent tile. I inspected the originals without adding imagery to the checkout. These checks are qualitative. The images lack independent local control at these sites.

- At BIN 3029669 the 1924 and 2024 tiles show a structure north of the east–west road beside a diagonal corridor. The 2024 red roof near pixel (243,95) extends onto the tile to the east. Aerials cannot choose the legal address or prove unchanged fabric.
- BIN 3029639 near (180,203) shows a changed roof arrangement between 1996 and 2024. Neither survey identifies the exact date of change.
- In 2024, Turner Towers spans a tile seam near (234,195). BIN 3423681 near (234,193) lies on a curved, planted roof near parking. BIN 2117970 at (2,151) adjoins school courts. These warrant complete neighboring tiles for inspection.

## Replacement coverage after separation

[Computed WGS84 envelopes](../../research/r1/outliers/coverage.json) retain the current study frame plus every retained review geometry with 0.00020° longitude and 0.00015° latitude padding, about 16–17 m per side. Keep the study membership fixed when increasing source coverage. Querying new objects out to the enlarged image edge would repeat the problem.

| Area | Inside / edge / outside before | West, south, east, north | z18 tiles per epoch |
| --- | --- | --- | ---: |
| Charlotte Street | 164 / 5 / 14 | −73.8969896, 40.8314904, −73.8883498, 40.8388991 | 64 |
| Eastern Parkway | 76 / 3 / 17 | −73.9738938, 40.6691278, −73.9620985, 40.6766221 | 90 |
| Union Square | 249 / 64 / 0 | −73.9941117, 40.7327894, −73.9862752, 40.7391065 | 42 |
| Astoria | 710 / 89 / 0 | −73.9254349, 40.7608202, −73.9183355, 40.7663602 | 36 |
| Separate BIN 3029669 | one off-image site | −73.9617551, 40.6632980, −73.9610258, 40.6639167 | 2 |

The unsplit Brooklyn request including the outlier would take 154 tiles. Use two overlapping Brooklyn jobs at inclusive x 77205–77210 and 77210–77214, y 98595–98603, deduplicating column 77210. Keep each below the 64-tile job cap. Verify source completeness, seam consistency, registration, DEM extent and overlay transforms per epoch. Do not stretch the original image over new bounds. The 161 edge cases include 9 historical expansion footprints whose dates still need separate review.

Run `python research/r1/outliers/check.py` to replay offline with Shapely and pyproj. Pass the original QA extents CSV as its sole argument to refresh the exception list after a digest check. [capture.py](../../research/r1/outliers/capture.py) accepts the same CSV for an optional new read-only city comparison. Preserve later observations as separate versions.
