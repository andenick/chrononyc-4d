# Wallabout Market and the changing eastern edge of the Navy Yard

**BK0261 needs a market chronology before any shed numbers are assigned.** In the private reader, open `#BK0261/1924/plan/dated` and compare with 1951 in plan and 3D. In 1924 the eleven dated outlines concentrate near the southern edge. Most of the visible long roofs across the frame have no candidate mass. A 1918 oblique shows parallel rows east of the basin in a pattern consistent with Wallabout Market. By December 1944 the southern roof group and cross streets look much closer to the 1951 aerial. Record two different configurations. Leave the demolition interval, ownership, heights and individual lot joins open.

The name of the modern study area can mislead a search. The [earlier challenge](CITY_SURVEY_GAPS.md) called for matching numbered sheds to the roofs. The official 1913, 1925 and 1932 plans concentrate on the yard **west** of the channel. Their own eastern margins give little support for the parallel rows across the water. In particular, the shaded basin and slips in the reader should be checked against both banks before naming a dock. The USGS Brooklyn map supplies broad context at 1:62,500. It cannot resolve these rows.

## What to inspect

1. In the 1918 NH 117794 photograph, look just **left** of the conspicuous diagonal causeway, toward the upper left of the image. The camera appears to face broadly south. Two low rows run toward the camera beside a wide apron. Five bands face the far cross street, with three narrow frontages ending nearer the open area. Another edge is lined by trees. In the 1924 north-up reader, east is instead on the right. Look for the wide pale apron northeast of the clustered rows, a short angled roof on a pier and a separate narrow finger into the water. The runs of roofs approach the southern avenue. Do not assume the three darker bands southwest of the basin were present in 1918. Open-looking rectangular patches appear there in the oblique.
2. The April 1941 Wallabout storefront photograph records a stepped brick gable, three upper sash windows, a small central arch, a deep canopy turning the corner and a curb below it. The handwritten board identifies 133 West Avenue, D.P. 66, block 2255 lot 10. A second frame at 1215 Metz Street shows an exposed joist ceiling, ladder and upper opening in a deep narrow space. The record title says “Building 2024” but the handwritten caption reads “Bl. 2024”. Retain the transcription conflict. These are evidence of architectural types and recorded addresses. Neither frame has a secure match to an individual 1924 roof.
3. The December 1944 NH 93235 view shows a ribbed roof north of a crossing, with a broad low rectangle and narrower blocks south of the crossing. The large 1951 roof west of the narrower pair is visible in the tilted photo plane with no corresponding mass. The old broad apron and long row pattern have changed. Aerial dates alone cannot establish which buildings were rebuilt or how much earlier fabric survived. Reconcile the [later retired record problem](CITY_CROSSCHECK.md) separately.

I inspected the app’s five-panel Survey strip for BK0261 (SHA-256 `6926e67c286bc2002117fb97d0e7a653af18455372000e83f35362c855923b2f`) and the private 1924 and 1951 aerial, outline and WebGL comparison strips (`42f65d9f5ca4e8703c68caa2700115b7d5ebdbb1b76c2442faffd6675f77cad8` and `b41a811f7a71e8e5816dd163da1c2b47046052c67315abfd4b302437a721a018`). I used the larger NYC mosaics below to check the apparent alignments. A larger crop of the same survey adds detail only.

## Two local registration tests

The [frame register](../../research/citywide/frame-sources.json) places the 463.601 m window between −73.970947266, 40.697299009 and −73.965454102, 40.701463604. Reassemble the [1924 mosaic](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer) and [1951 mosaic](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer) from the city services. Append `/tile/18/{row}/{column}` for rows 98572 through 98575 and columns 77208 through 77211. Paste 256-pixel tiles without scaling, column increasing rightward and row downward. SHA-256 digests of the unencoded 1024² RGB buffers in row order are `e923531ddc2ba1e1003defbab3c9653cdf47dfc8c47713c3a8b0bd4c77e8d5c6` and `e226cc7c8c9bf3ca6fed639caf613539c345311c05ef78eed21d02e37d27e254`. Credit NYC OTI and NYS DOS for the respective [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) study layers. The published metadata describes manual georeferencing. Positional errors may be shared across mosaics.

Measure from the top left. Pick approximate roof-end midpoints and corners in the photos and corresponding features in the north-up layers. The oblique photographs have unknown camera calibration, parallax and lens distortion. These are tentative image-to-image associations. In the first fit most of the features lie on similar rows of buildings. A few metres of error could change the selected storefront. No control is a surveyed ground coordinate.

| Comparison | Points fit / withheld | Fit RMS | Withheld RMS | Largest withheld error |
|---|---:|---:|---:|---:|
| NH 117794 to 1924 | 9 / 5 | 5.2 m | 8.6 m | 15.7 m |
| NH 93235 to 1951 | 9 / 7 | 6.0 m | 5.0 m | 9.2 m |

For the first case use the original 5399 × 4148 NH 117794 JPEG with 650 subtracted from y. In the second use the original 5714 × 4492 NH 93235 JPEG cropped at (4060,2350) to the lower-right edge and resized to 849 × 1100. The four columns below are oblique x, y and north-up X, Y. The first five pairs in 1918 mark the nearer ends of the five rows approaching the avenue. The last five pick the far ends. The intermediate points sample two rows beside the open apron. In 1944 the first eleven points are on the three southern blocks and the remaining five follow the edge of the northern sheds. An unweighted projective fit uses eight parameters. Withheld points were excluded from fitting but picked by the same reviewer. They test the visual hypothesis, with no independent field survey.

```python
import numpy as np

def check(points, fit):
    pairs = np.array(points, dtype=float)
    A, b = [], []
    for x, y, X, Y in pairs[fit]:
        x, y = x / 1000, y / 1000
        A.extend(([x,y,1,0,0,0,-X*x,-X*y], [0,0,0,x,y,1,-Y*x,-Y*y]))
        b.extend([X,Y])
    H = np.r_[np.linalg.lstsq(A,b,rcond=None)[0],1].reshape(3,3)
    projected = np.c_[pairs[:,:2]/1000,np.ones(len(pairs))] @ H.T
    d = np.linalg.norm(projected[:,:2]/projected[:,2,None] - pairs[:,2:], axis=1)
    m = d * 463.601 / 1024
    hold = np.delete(m,fit)
    print(np.mean(m[fit]**2)**.5, np.mean(hold**2)**.5, max(hold))

check([
 [675,297,857,582], [807,306,774,580], [968,308,664,584],
 [1276,258,530,656], [1453,267,414,654], [1032,410,550,410],
 [770,423,675,393], [555,548,683,216], [790,554,545,213],
 [950,118,860,895], [1096,125,767,895], [1260,136,662,890],
 [1493,157,531,881], [1662,157,411,871]
], [0,2,4,5,7,8,9,11,13])

check([
 [259,715,430,596], [424,759,558,599], [176,973,439,845],
 [349,1018,561,855], [504,756,621,589], [610,789,698,603],
 [430,1017,621,840], [530,1051,693,848], [653,799,724,608],
 [803,843,833,619], [574,1068,726,850], [326,510,462,440],
 [419,539,531,451], [487,545,594,459], [576,600,649,451],
 [751,649,763,470]
], [0,2,3,5,9,10,11,13,15])
```

As an approximate replay anchor, 1924 pixel (675,393) is near −73.9673263, 40.6998653. Do not extrapolate either transform beyond the selected group or apply the fit to the city model.

## Source ledger

Accessed 29 December 2026 UTC. The links lead to the catalog pages on Wikimedia Commons. Hashes are for the original JPEG downloads. NARA records arrived through the National Archives at New York and DPLA and credit Department of the Navy bureaus or the Third Naval District. Those records identify the work as public domain in the US. The 1944–45 photographs are identified as official US Navy works. The Naval History and Heritage Command holds the 1918 photograph. The photographer is unknown. Adam Cuerden restored the JPEG used here. Commons labels the older work US public domain and the restorer grants use with attribution requested. Exact exposure dates and titles here follow the catalogs unless a conflict is stated. Private comparison only. Do not infer reusability of adjacent records or rights outside the US.

| Record | Date or revision | Visual finding | SHA-256 |
|---|---|---|---|
| [NARA 6880535](https://commons.wikimedia.org/wiki/File:June_30,_1913_Annual_Report_Plan,_Revised_to_Dec._31,_1913_-_DPLA_-_defb039dcb1bae241dd066c534266ab2.jpg) | Revised 31 Dec 1913, recorded 23 Jan 1914 | The plan shows the causeway flanking the ordnance area. The basin margin clips the market side. | `7ca458bd7cd04a33b8c231195617c6f3969c3e03a931f97f55aa695590d7d512` |
| [NH 117794](https://commons.wikimedia.org/wiki/File:Navy_Yard,_Brooklyn._New_York._1918_-_NH_117794.jpg) | 1918 | The upper left shows low roof strips on both sides of a group of narrow lanes, with a wide pale apron. Used in the first fit. | `77104c20f5d69c19608304f86d1194f3d96672d0e6a1a7923bc2d4b90e78193b` |
| [NARA 6282548](https://commons.wikimedia.org/wiki/File:Yard_Survey_Map_with_Graphic_Coordinates_-_DPLA_-_66daa698ea79bae71998d439706c1b83.jpg) | Conflict, printed 30 Jun 1925 | The description says 1915–17, but the lower-right title says June 30, 1925 and a 1918 pier line appears above. Reject the earlier attribution. | `f141a4ac7ada5e46a044ff60846b2bfbd67f02421e8bc84c52f521bfe360b0e7` |
| [NARA 6282492](https://commons.wikimedia.org/wiki/File:Map_of_U.S._Navy_Yard_Showing_Conditions_June_30,_1932_-_DPLA_-_401963833dfd04c2f098986204ab62be.jpg) | 30 Jun 1932 | The plan labels Wallabout Basin and Clinton Ave. The two piers run toward the west. The roster concerns the military side. | `52c423beb72397d52f670bda897ba7301a10a75ace55dd274408212190367cf2` |
| [NARA 164912300](https://commons.wikimedia.org/wiki/File:Photograph_of_exterior_Wallabout_Market,_D.P._66,_Lot_10,_Bl._2255,_133_West_Ave._-_DPLA_-_d6f91cc8b68e5af9dd2babc76a02231d.jpg) | 20 Apr 1941 | Corner elevation at 133 West Avenue, with a canopy projecting past a side opening. Read the date and lot from the board. | `a7642a00eaae2639598c0c53ba98193d4790065f7a1ad6c3aa5e6966b0418ddb` |
| [NARA 164911720](https://commons.wikimedia.org/wiki/File:Photograph_of_interior_Wallabout_Market,_D.P._4,_Lot_25,_Building_2024,_1215_Metz_Street,_Wall._Basin_Storage_Terminal_G.V._ground_floor_-_DPLA_-_fe7db7acc6c09efb9361facc1d2e61e6.jpg) | 22 Apr 1941 | At 1215 Metz Street, a ceiling opening and high windows are visible. Match the handwritten lot before any address join. | `06b264ff6ee1868cc11283b0c7b7a3a3888df8b78f68a7aaea05dd4d0a1f77d8` |
| [NH 93234](https://commons.wikimedia.org/wiki/File:New_York_Navy_Yard,_March_1944.jpg) | 9 Mar 1944 | The pier and crane silhouette are visible, but smoke and the broad angle obscure much of the new roof group. Context only. | `1bed8459990220e097d2a925956984b3ad2f996ecb726403de0d55a69fd44b36` |
| [NH 93235](https://commons.wikimedia.org/wiki/File:New_York_Naval_Shipyard_aerial_photo_01_in_December_1944.jpg) | 2 Dec 1944 | The dark dock fingers and the long roof at lower right are both legible. Used in the second fit. | `4dcc1ff2a6d50bb1c21a36c8f6e450b8ae57f0c26ab1a6acb76864b2145dabcf` |
| [BuAer 290081](https://commons.wikimedia.org/wiki/File:New_York_Navy_Yard_aerial_photo_1_in_December_1944.jpg) | 2 Dec 1944 | An opposite view shows the smoking stacks and several vessels at piers. The lower edge is veiled. The new bands appear at upper left. | `ee0bd76807df8246b9b26a7857a2a3bde75a3a32eda4d70d6b92e64d083dfda2` |
| [NH 93239](https://commons.wikimedia.org/wiki/File:New_York_Naval_Shipyard_aerial_photo_01_in_April_1945.jpg) | 15 Apr 1945 | A bright facade and a dark ribbed roof run across the lower left. Much of the basin is in heavy shadow. | `c9bdf1e8ed3230817bb1c8b091bfcad7e00879bf7023af12b8106c20343edb4d` |
| [NH 93240](https://commons.wikimedia.org/wiki/File:New_York_Naval_Shipyard_aerial_photo_02_in_April_1945.jpg) | 15 Apr 1945 | From a steeper angle the paired bands occupy the bottom, with a narrow entrance and a branching quay beyond. | `a426f25e957314ce6c1aaa94d62e7e162693e150173b9deac21a56ffc93b51db` |
| [BuAer 332720](https://commons.wikimedia.org/wiki/File:New_York_Navy_Yard_aerial_photo_1_in_April_1945.jpg) | 15 Apr 1945 | The framing and crane position closely resemble NH 93239. Treat these as potentially related images, with no independent replication credit. | `b3f71d4a8c29958084369db95ddd1bd06953769c4965875cfd27a180801825eb` |

## Exclusions and next challenge

- [Hyde and Ullitz, 1911, volume 1](https://archive.org/download/ldpd_10827094_000/ldpd_10827094_000.pdf#page=4), Columbia University Libraries, PDF SHA-256 `0bd0d1134909a240832130d8b59b0bb6ade99d62aebdf8f2598cf687b6574514`. The title and index on PDF pages 3–5 cover sections 1–4. The index points toward volume 2 beyond the plotted plates. Reject volume 1 as evidence of these market lots or Brownsville. This historical US print edition predates 1931.
- [Separate 1914 archive plan](https://archive.org/details/GeneralPlanOfTheUnitedStatesNavyYardNewYorkNyPlanNo1Of3Showing) lists CC BY-NC-ND in its metadata. No image acquired. Other Wallabout results without a verified image remain unexamined. Requests returning access checks or rate limits were left unresolved.
- Seek dated block and damage-parcel maps tying 2255/10 and the Metz Street parcel to street edges. Reserve at least three independently surveyed ground points around the basin, an independent view of the eastern rows and a plan showing both banks. Repeat with another reviewer blind to the picks above. Date the removal of individual market buildings separately from later yard construction. Keep the BK1602 Brownsville gap in the [coverage queue](CITY_SURVEY_GAPS.md).
