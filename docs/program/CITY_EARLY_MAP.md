# Union Square and Grand Army Plaza on the December 1898 Brooklyn sheet

**Use the map to check street patterns. Keep individual placements open.** Both pilot windows contain recognizable open spaces, but three plausible pairs of marks disagree by roughly 49–71 m. These are visual comparisons across eras. They cannot establish a common translation, a historic building boundary or an Arch shadow control.

## Source and date

[US Geological Survey, Brooklyn quadrangle, New York, sheet 139309](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/62500/NY_Brooklyn_139309_1898_62500_geo.pdf). The bottom right reads “Edition of Dec. 1898.” The lower left credits US Coast and Geodetic Survey triangulation, federal and New York City topographic work and New York State cooperation. Survey years are 1888–89 and 1897. The printed scale is 1:62,500 with 20-foot contours above mean sea level. The compilation cannot date any one symbol. This sheet may share measurements with the earlier Brooklyn work and [Staten Island sheet](CITY_1898.md). Count no independent replication from matching symbols alone.

The published 1898 map is public domain in the US. Its embedded FGDC XML reports `accconst` as “None” and `useconst` as “None.” followed by warnings about changed conditions and critical applications. The file format notice concerns TerraGo implementation rights. Only private study was undertaken. No raster redistribution or geometry approval.

Retrieved 2026-12-29 UTC, HTTP 200, 9,204,851 bytes. SHA-256 of the PDF is `6c87d5911bd53fffc9599a4a76d820d9205ee77c0c69793ef9011f3b6f38e96d`. Its first embedded attachment hashes to `5f277b2fbf47d3d98e80110c167c02a36541c1f5f22fea58bfda7e63f951d322`. An edition trap emerged in [sheet 123122](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/PDF/NY/62500/NY_Brooklyn_123122_1900_62500_geo.pdf). Its filename says 1900, but the margin records a 1938 reprint and partial shoreline revision in 1924. Exclude that copy from pre-1924 shoreline checks.

## What the four app captures show

I compared bounded map details with the 1924 and 2024 aerial, dated plan and tilted WebGL panels for both sites. The four JPEGs inspected matched the corresponding captures from reader builds `12e689deef74` and `665a4a3746ac` byte for byte.

* **Union Square.** A rounded oblong interrupts dense blocks. A diagonal enters beside its northern end and the streets diverge around a triangle to the south. The 1924 view shows the same broad arrangement and paths inside it. A bright horizontal scan defect cuts across the northern paths in all three views. The 2024 raised blocks frame a darker interior and the southern wedge. The map's heavy block strokes cannot settle roof gaps in the 1924 model.
* **Eastern Parkway.** A blue circle lies within the western oval, with a black mark farther south and a separate elongated blue feature southeast. The 1924 oval has a pale ring around a dark interior, a dark form near its southern end and an angular dark water-like patch southeast. In 2024 the central paths and southern form remain visible while the southeast patch overlaps a bright angular roof candidate. Neither blue symbol establishes a particular structure or a replacement date.

## Repeating the location check

Read page 1 of 139309 with origin at the top left in PDF points. The printed northwest corner is 74°00′ W, 40°45′ N and the southeast is 73°45′ W, 40°30′ N. Project [window bounds](../../research/citywide/frame-sources.json) from WGS84 longitude and latitude into `+proj=poly +lat_0=40.5 +lon_0=-73.875 +datum=NAD27 +units=m`. Offline PROJ selected inverse NAD27 to WGS 84 (4). The GeoPDF's NAS-E datum describes the scan registration. Apply its matrix as follows.

```
x = (E + 13061.889004) / 22.048611111
y = 1445.64 - (N + 2334.856423) / 22.048611111
```

Window centers project to (148.61, 151.70) for Union Square and (232.20, 465.76) for Eastern Parkway. Inspect ±52 points horizontally and ±46 vertically at 10 pixels per point. The table compares hand picks to the 320 × 320 north-up aerial panel. Interpolate pixel centers within the projected window corners. Distances use 22.0486 m per PDF point.

| Candidate comparison | Map point | 1924 pixel from top left | Approximate separation |
|---|---|---|---:|
| Union Square oblong center | 148.25, 149.45 | 157, 160 | 50 m |
| Plaza blue circle and oval interior | 225.05, 460.75 | 57, 124 | 71 m |
| Plaza black mark and southern form | 226.75, 465.75 | 70, 198 | 49 m |

The symbol centers may represent different features. Enlarging the scan adds no precision. Check a dated, large-scale park survey with independent control before assigning any of these marks to objects.

## Is the scan displaced?

I checked the printed inner border and grid separately from the park features. For this internal check, take the printed longitude and latitude as NAD27 (EPSG:4267) in the scan's registration and apply the same projection and matrix. Inspect ±16 points around each prediction at 10 pixels per point, or ±18 for the interior cross. I picked the ink intersections by eye. The last decimal places below record pixel centers for replay.

| Printed intersection | Predicted PDF point | Ink pick | Separation |
|---|---|---|---:|
| NW | 113.616, 80.312 | 113.65, 80.25 | 1.6 m |
| NE | 1071.210, 80.312 | 1071.65, 80.65 | 12.2 m |
| SW | 111.827, 1339.404 | 111.55, 1339.25 | 7.0 m |
| SE | 1072.999, 1339.404 | 1073.65, 1339.35 | 14.4 m |
| West, 40°40′ N | 113.019, 500.016 | 113.35, 500.15 | 7.9 m |
| North, 73°55′ W | 432.814, 80.615 | 432.95, 80.75 | 4.2 m |
| 73°55′ W, 40°40′ N | 432.615, 500.318 | 432.85, 500.25 | 5.4 m |

The four corners give a 10 m root mean square separation. Line width matters. A three-pixel pick shift here means 6.6 m, and mistakenly choosing the outer vertical rule at the northwest corner gives 52 m. The three grid checks nearest the study area fall within 8 m. Together these checks make a uniform 49–71 m error in the PDF placement unlikely. Symbol generalization and uncertain feature correspondence are larger concerns. The grid may itself have supplied the scan controls. This check cannot separate original survey error, changes between dates, local paper distortion, datum uncertainty or aerial registration. Keep both park tests open.
