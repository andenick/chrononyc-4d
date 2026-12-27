# R1 engineering review of Charlotte Street and Grand Army Plaza

**Private diagnostic work. No historical view accepted.** Seven records warrant a display hold. The study preserves the original selections, even where current evidence contradicts them. The [viewer holds](../../viewer/src/scene/EvidenceHolds.ts) are separate from those records. Public Pages and R2 remain held. No source below grants release approval.

## Findings that change what should appear

| Camera | Action | Why | Required to reconsider |
| --- | --- | --- | --- |
| V-BX-01–04, 08, 10, 12 | Withhold the three 1565 proxies from ordinary 3D, picking, minimap and dependent details. Keep the modern BIN separate. | The three proxy centers lie over 100 m from the current address. Their modeled phases disagree with the Wave 6 working chain. | Resolve the block, historic address and lot renumbering against dated tax maps, street directories and a register of lot changes. Independently match a permitted image and its camera. |
| V-BX-01 | Withhold BIN 2127567 as a dated historical building. | 1400 Stebbins Avenue inherited a default 1940 start from a missing year. | Obtain a dated permit, survey or bounded interval. Show present survey context separately if useful. |
| V-BK-04 | Withhold the reservoir, water plane, seasonal overlay and terrain delta together. | The modeled basin, 1924 water and actual terrain depression have three different centers. | Trace the permitted original plan and basin, tie walls and gatehouse to controls and rebuild all layers in one coordinate frame. |
| V-BK-05 | Withhold the columns and pavilions group. | A decoded model base intersects a modern curb. The plan rectangle omits parts of both pavilions. The dossier's LPC number disagrees with the scenic register. | Locate all six foundations independently, distinguish phases and verify the protected-site reference. |
| V-BK-05 | Withhold Bailey Fountain and its plume. | NYC Parks and two OTI epochs favor a location about 20 m from the model. | Verify basin dimensions, center and seasonal state against a separately dated plan before rebuilding the mesh, marker and effect. |

The holds remove contested assertions from default views. Empty space conveys **no modeled state**. It cannot establish demolition, vacancy, cause, personal conduct or occupancy. The [South Bronx review log](../ethics/P3_REVIEW_LOG.md) remains open.

## Resolving the 515 dossiers without tiles

[All 794 rows](../../research/r1/pilots/dossiers.csv) carry stable building UIDs. Prefix the UID with `BX/` or `BK/` for the work inventory. Retain BIN and BBL as strings. A lot can have multiple buildings. The 594 Bronx live dossiers contain 547 distinct lots, and the 192 Brooklyn live dossiers contain 172. A BBL-only join would collapse distinct records.

| Pilot | Joined rows | Replaced before dossiers | Curated | Dossiers | Live leaves | Total leaves | Dossiers without leaves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BX | 594 | 0 | 3 | 597 | 180 | 183 | 414 |
| BK | 193 | 1 | 5 | 197 | 91 | 96 | 101 |

The [offline audit](../../scripts/r1_pilots.py) checks each source geometry and BBL against the read-only DuckDB joined table by BIN. It replays the selection in [the builder](../../scripts/build_dual_slice_tilesets.py), using the exterior with the most vertices, including the repeated closing vertex. It preserves input order across equal sort keys. `live_index` is zero-based. `rank` is one-based among candidates surviving the filters.

1. **rim, 85 BK.** Within PLAZA_RIM_BLOCKS, require an address containing `PLAZA ST ` or one of the six explicit corner returns. This branch precedes the other BK filters.
2. **replaced, one BK.** BBL 3011830002, BIN 3029665 is the Library replaced by the curated hero. Its raw UID `bldg_bk_b1183_3029665` was already dropped by [enrichment](../../scripts/run_dossier_enrichment.py). It appears in the [audit](../../research/r1/pilots/audit.json) outside the 515.
3. **south, 16 BK.** BBL 3011830001 with mean latitude below 40.6705. All share the same lot. Preserve their separate BINs.
4. **cap, 414 BX.** Sort showcase first, then by the hypotenuse of longitude and latitude deviations from the pilot center multiplied by 85,000 and 111,000 respectively. This is a ranking approximation. Keep ranks 1–180. Ranks 181–594 lack leaves because of capacity.
5. Add the eight curated states. Check exact agreement among selected UIDs, leaf URI, dossier, tile and minimap. Compare the source polygon to the minimap, including surveyed overrides for Arch BIN 3347227 and Library BIN 3029665. Check local viewer and distribution GLB byte equality, then hash the GLB. The polygon check does not guarantee agreement with actual mesh extents.

This explains every omission mechanically. None resolves historical presence. Before changing coverage, test a spatially paged selection with per-epoch budgets and a distinct label for off-page evidence. Increasing the cap alone can breach rendering budgets.

## Dates and the Charlotte Street identity test

All displayed intervals below are model choices. The audit converts EDTF to half-open dates and checks inclusive ISO endpoints in both manifests. The original selected leaves active before display holds and camera culling vary by date.

| Pilot | 1924-07-01 | 1940-07-01 | 1977-10-05 | 1986-07-01 | 2026-07-01 |
| --- | ---: | ---: | ---: | ---: | ---: |
| BX | 21 | 35 | 37 | 108 | 181 |
| BK | 57 | 85 | 90 | 90 | 95 |

[NYC Open Data receipts](../../research/r1/pilots/input/nyc.json) include retrieval time, query, response digest and returned fields. [BUILDING](https://data.cityofnewyork.us/d/5zhs-2jue) returned the exact stored photogrammetric footprint of BIN **2010282**, BBL **2029660032**, 1985, roof 17.9 ft. [MapPLUTO](https://data.cityofnewyork.us/d/64uk-42ks) agrees on address, lot, one story and year. [AddressPoint](https://data.cityofnewyork.us/d/uf93-f8nk) puts house number 1565 inside that footprint. These municipal products can share underlying records. They establish a current identity with reported year, without certifying a January 1 opening, original facade, chronology or predecessor.

The [Wave 6 working chain](../../research/wave6_hyperplan/findings/WS13_buildings_charlotte_st_1565_chain.json) instead cites **2029770020**. The two-lot PLUTO query returned only 2029660032. [BUILDING_HISTORIC](https://data.cityofnewyork.us/d/ipkp-snf6) returned zero rows for the bounded BIN or either base BBL. Historic coverage is selective. Neither absence establishes a former lot identity.

| State | Wave 6 | App interval, end exclusive | East / north from BIN centroid in m | Center / minimum edge separation in m |
| --- | --- | --- | ---: | ---: |
| Tenement | 1912–1973 | 1924-01-01 to 1977-01-01 | −48.06 / +89.58 | 101.66 / 81.64 |
| Ruin | 1974–1979 | 1977-01-01 to 1980-09-01 | −48.06 / +89.58 | 101.66 / 81.64 |
| Ranch proxy | 1985–2026 | 1984-03-01 to 2027-01-01 | −49.76 / +90.67 | 103.43 / 87.14 |

The first two use the same rectangle. The nearest current footprint is 1510 Boston Road, at edges 23.09 m and 28.58 m away for the two distinct rectangles. Modern curb 14225005601 runs 13.25 m through the tenement and ruin outline and 1.13 m through the ranch. A modern curb cannot locate a historical street by itself. The model leaves 1980-09-01 through 1984-02-29 uncovered. After January 1985 both the ranch proxy and the actual BIN would appear. The six-story tenement's tile typology says new law while its dossier says old law. The five-story shell carries no dated explanation of that change. The contemporary BIN has one story and the proxy ranch 1.5. Preserve those disagreements for review.

The original 1024 px NYC OTI 1924 and 1951 mosaics show dense roof rows around the present BIN projections at approximately (484,635) and (482,640). The proxy falls near the curved transportation corridor at (417,500) and (413,505). In [1996](../../viewer/public/orthos/charlotte_st_1996.png) and [2024](../../viewer/public/orthos/charlotte_st_2024.png), inspect the residential row near (362,481) and the road near (309,379) on the **768 px** images. This visual check cannot identify a historical street number. No exact 1977 frame, signed community determination or loss cause was inferred.

Other chronology risks remain. The Bronx rule `year_built >= 1983` labels 385 buildings rebuilt, including 144 live leaves. Both BINs 2126571 and 2127567 default to 1940, with the former excluded by capacity. BK BIN 3029628 at 135 Eastern Parkway has a 1926 joined year and a 1927 override. Check construction versus opening before choosing precision. The 1984 Bronx rubble and regrade terrain windows overlap for a year. The Library's modeled 1941-02-01 start and reservoir's 1941-01-01 exclusive end refer to distinct locations. Neither establishes vacancy in January.

## Brooklyn placement checks

Distances are planar EPSG:32618 metres. The 1924 and 1951 curb checks fit raw 1024 px image coordinates directly to local UTM with affine least squares. For each target, hold back every observation belonging to the three nearest distinct curb IDs from [16 controls per pilot](../../data/curated/aerial_gcps.json). This grouped stress test reuses the same observations as production registration. It is a development check, with no independent acceptance credit.

| Anchor | 1924 median / maximum m | 1951 median / maximum m |
| --- | ---: | ---: |
| BX tenement or BIN 2010282 | 4.29 / 5.06 | 3.11 / 4.31 |
| BK Arch or columns | 1.09 / 2.81 | 1.24 / 1.84 |

BX misses a 2 m median and 5 m maximum screen. BK clearing this local screen does not resolve the [Arch shadow](../handoff/P2_ALIGNMENT_CHECK.json). NYC Parks #1463 is 4.54 m from the surveyed Arch footprint centroid. Keep the surveyed outline. The Parks dedication fields distinguish October 21, 1892 for the Arch, 1898 for the Quadriga, 1900 for the Army and 1901 for the Navy. Split sculpture phases before claiming an accurate 1892 view. Treat January 1 values as uncertain year precision until confirmed.

**Columns.** The [LPC scenic register](https://data.cityofnewyork.us/d/qexa-qpj6) lists Prospect Park as LP-00901 dated November 25, 1975. The dossier's LP-00902 should be withheld pending designation review. The four curb segments in the plan rectangle are 19225019067, 19225019069, 19225019070 and 19225019084. The last also crosses 3.01 m of the eastern column base. The audit polygonizes ground edges from the six actual GLB boxes through the ENU-to-ECEF transform. Each pavilion extends 13.24 m² beyond the minimap polygon. NYC Parks #289 Four Eagles lies 13.71 m from the rectangle center and carries a 1901 dedication. This single monument point cannot validate all six positions or the combined 1894 start.

**Bailey Fountain.** The [Parks register](https://data.cityofnewyork.us/d/6rrm-vxj9) point #70 lies 20.16 m from the model center. In the [1951 image](../../viewer/public/orthos/eastern_pkwy_1951.png), sample x=323–347, y=304–337. At grayscale thresholds 90, 105, 120 and 135, the sole enclosed dark component over 20 pixels falls 2.46–2.92 m from Parks and 21.40–21.69 m from the model. The manually read [2024 basin](../../viewer/public/orthos/eastern_pkwy_2024.png) near (336,319) agrees within a pixel with Parks. The component includes shadow and water. Its center is unsuitable as a survey tie.

**Reservoir.** In the [1924 image](../../viewer/public/orthos/eastern_pkwy_1924.png), inspect x=560–759 and y=500–714. Apply thresholds 85, 95, 105 and 115, then close the thin mosaic seam vertically over five pixels. The enclosed dark area over 10,000 pixels centers near (655,607). It lies 67.77–67.83 m from the model center and 96.19–96.81 m from the mean minimum of the decoded 16-bit RG terrain grid. Those two generated centers are 79.32 m apart. Threshold spread measures sensitivity to one parameter. It omits registration, vintage and interpretation uncertainty. Both water checks use the native 768 px Web Mercator rectangle, with pixel centers offset by one half. They do not reuse 1024 px control coordinates.

## Rebuilt Bronx buildings in the private scene

The [existing grammar](../../src/chrononyc/architectural_grammars.py) generated axis-aligned boxes around 144 live rebuilt footprints. Tracing their largest closed base polygons from decoded GLB ground edges yields a median intersection-over-union of **0.5802** with the source footprint. For BIN 2010282, the 202.59 m² base covered a 118.17 m² footprint with IoU 0.5833. The [per-building and pair audit](../../research/r1/pilots/audit.json) records 42 pairs whose generated bases overlap by more than 1 m² while the city outlines overlap by less than 0.1 m². These collisions are modeling errors.

The [private massing pass](../../scripts/r1_pilots_ranch.py) rebuilds only those 144 GLBs on a fresh external copy. It converts every original vertex to ENU through the pilot's stored ECEF frame, extrudes the actual perimeter, preserves the height cap and omits unsupported doors, steps and garage openings. It checks all 594 source neighbors spatially. Detached class A2 upper walls may retain style 5 on clear faces, while foundations, roofs, shared walls and uncertain attachments stay opaque. All materials are inherited approximations. The old age-based classification groups six- to eight-story buildings alongside low houses. Only the 100 class A2 cases receive an approximate gable along the longest oriented-box axis. Its rise is bounded by 1.5 m, 35% of the half-width and 22% of the height. The other 44 receive provisional flat caps. The three historical proxies remain untouched.

The staged proof on this checkout re-read the actual float32 GLB vertices. Minimum IoU against the projected exterior was **0.9999948**, maximum Hausdorff distance **0.0000154 m** and BIN 2010282 IoU **0.9999995**. No rebuilt pair introduced over 0.01 m² of new overlap. The 144 GLBs contained 6,529 triangles, including 17 tiny triangles below 0.000001 m² and zero degenerate triangles. All roof triangles point upward, and the aggregate projected roof area agrees with the base within 0.1% for every building. These figures measure numerical transfer of current footprints. No historical wall, roof pitch or material was surveyed by this procedure.

## Mesh containment and dependent details

The [private bounds pass](../../scripts/r1_pilots_bounds.py) measures every packed GLB POSITION after mapping mesh coordinates to local east, north and up as (x, −z, y). **277 of 279** original leaves extend more than 1 cm beyond their declared box. The other two exceed by 0.397 mm for the ruin and 7.572 mm for the Library. The largest BX overrun is 2.95 m. The reservoir tower reaches 37.5 m against a 12.2 m box. The Arch overruns by up to 4.36 m horizontally. The pass expands half axes outward with a millimetre guard, preserves centers and transforms and expands the parent to contain every leaf. It touches copied manifests only. This corrects culling bounds and leaves all geometry, dates and historical questions unchanged. Running the bounds pass directly on a fresh original copy expands all 279 leaves. Running it after the Bronx correction expands 179 BX and 96 BK leaves. The remaining four already contain the revised vertices.

[Instance evidence](../../research/r1/pilots/instances.csv) covers 2,368 objects keyed by pilot, group and zero-based ordinal. All 1,797 procedural ornaments reference a selected host and exactly match its modeled whole-year range. They require host-level suppression too. All 57 lamps carry an all-era mask. Neither lamps nor ornaments have individual archival verification.

The 440 census trees all received a modeled planting year of 1955. Their observation belongs to the 2015 census. Of 320 raw versus rendered name differences, 111 are possible name or cultivar variants and 209 substitute a different taxon. Another 103 labels agree case-insensitively and 17 lack a raw taxon. The 74 extra trees are procedural anchors. Preserve the recorded species, label any rendering surrogate and separate observation year from unknown planting date.

## Reproduce and inspect

From the repository root with the project environment active, run

```bash
PYTHONPATH=src python scripts/r1_pilots.py
PYTHONPATH=src python -m pytest -q tests/test_r1_pilots.py tests/test_r1_pilots_bounds.py tests/test_r1_pilots_ranch.py
```

Use Shapely 2.1+ with GEOS 3.10+ for constrained roof triangulation. The first command refreshes only the three derived audit files. The second replays the data, mutates missing or conflicting records and verifies all 279 private leaf and root boxes on temporary copies, including idempotence, malformed GLBs and source-path rejection. The tests first failed with missing evidence and bounds code. Adding the fourth curb exposed a real additional crossing. Vertex checks also caught sub-centimetre errors in the last two boxes and the need to enlarge parent bounds.

To stage a fresh private review, [the review builder](../../scripts/r1_review.py) calls `fix_private_ranches(destination)` before `fix_private_bounds(destination)`. Inspect the per-UID roof assumptions, measured errors and GLB hashes in the private `review/ranches.json` and culling changes in `review/bounds.json`. Original generator cache keys and source byte counts remain baseline values. They cannot certify the staged assets. Discard the external build to return to the baseline.

The [city query helper](../../scripts/r1_pilots_observations.py) optionally prints a new candidate receipt for comparison. It makes read-only requests and never replaces the frozen evidence. [Curb inputs](../../research/r1/pilots/input/) retain bounded geometry excerpts from existing NYC OTI 5xvt-8cbk pilot snapshots with original SHA-256 and source IDs. Exact extraction time and curb vintage were unavailable. The audit reports intersections only against these selected lines. A blank result cannot establish the absence of all conflicts.

The original 1024 px visual spot checks used NYC OTI mosaics, CC BY 4.0, kept outside the repository. BX file SHA-256 values were `7d6f4b9148f10b1290df47bc0cb41de6700ac16fca1f6340414aac3c063adcde` (1924) and `f378316fa9101d7d2ef5bc2a863f4b10a1fea438d5b71ce3d766ee90a8b2e1d0` (1951). The offline replay uses control records and tracked source images. Historical conclusions still require source-family separation and [human visual review](VISUAL_REVIEW.md).
