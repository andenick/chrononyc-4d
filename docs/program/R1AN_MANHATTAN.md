# R1AN · A bend on Union Square East

**Keep the modern footprint out of the 1853 plan.** The alignment looks similar at a glance. On the insurance plate nine numbers face the bend. In the private app one 1988 record spans it. Even their proportions differ. There is no evidence here for positioning the earlier grocery, drawing a legal parcel or placing rails.

[Predeclared questions](../../research/r1/fortieth/manhattan/design.json) · [Nine open observations](../../research/r1/fortieth/manhattan/review.csv) · [Scope](../../research/r1/fortieth/manhattan/scope.csv) · [Sixteen citations](../../research/r1/fortieth/manhattan/trace.csv) · [Receipts](../../research/r1/fortieth/manhattan/receipts.json)

## Three cartographic tests

1. [W. Hooker, 1817](https://archive.org/download/bluntsstrangersg1817blun/page/n5_w870.jpg), upper edge, shows tapering blocks by Bloomingdale Road below the Parade. The dated title is in the lower right. [Blunt p37](https://archive.org/download/bluntsstrangersg1817blun/page/37_w610.jpg) describes the Bowery road reaching Bloomingdale where it meets Broadway. About 130 feet describes the road generally. It supplies neither a field measurement at the wedge nor a parcel dimension. I also inspected the Met's [Longworth plan 54.90.630](https://www.metmuseum.org/art/collection/search/380748) (1817, public domain), with the Bloomingdale and Third Avenue approaches near the sheet edge. This comparison leaves the ownership and first street alignment unresolved. Do not transfer a ward color to an individual property.
2. [D. H. Burr’s plan](https://archive.org/download/newyorkasitisin100will_0/page/n264_w975.jpg), drawn for *New York as it is* **1837**, labels Union Place beside the bend in the Harlem Rail Road. Follow Bloomingdale toward the separately named Madison Square. The map's own imprint and the volume's 1837 copyright line take precedence here over the catalog's 1833 series date. The foldout identified at leaf 265 gave a blank back, and the facing scan n264 contains the actual map. [Page 228](https://archive.org/download/newyorkasitisin100will_0/page/228_w420.jpg) places Vauxhall Garden near the junction and describes Lafayette Place cutting through it. “Near” fails as a match to the reserve. Neither the diagram nor the wording establishes track gauge, regular service or installed park planting.
3. William Perris, [Maps of the City of New York, IV](https://archive.org/download/ldpd_11894524_004/page/n0_w685.jpg), 1853, Columbia University Libraries via Internet Archive. On the [index](https://archive.org/download/ldpd_11894524_004/page/n1_w685.jpg), Union Park is an oval. The rectangle north and east at 20th–21st is [Gramercy Park](https://archive.org/download/ldpd_11894524_004/page/n34_w685.jpg). The title and index put [the west half of sheet 52](https://archive.org/download/ldpd_11894524_004/page/n28_w1400.jpg) in context. I verified the sheet number on the right half, n29. Read Fourth Avenue above the bend, Bowery below it, and Irving Place farther east. Between East 14th and 15th the facing numbers run 2, 4, 6, 8, 10, 12, 14, 16, 18. The bend falls between 14 and 16. No. 6 has a green wash. The reference uses dots for insurance classes. Counting dots as storeys would invent height. A frontage number need not be a door or an independent building.

## Independent numerical challenge

I selected this measurable line after inspecting the sheets. The specific landmark picks and perturbation grid are exploratory. Coordinates are pixels from the upper left of the unchanged 2400 × 2800 plate. Start at 15th (555,1157), take the bend (555,1241), end at 14th (780,1546). The lower-left ruler spans about 571 pixels from zero to 300 ft. For comparison I took zero-based exterior vertices 14, 11, 7 of 1083247 (10 Union Square East), each chord following one straight reach of its west side in local metres. The neighboring Savings Bank, 1017788, lies across 15th and cannot substitute.

| Outline | Short reach | Long reach | Short fraction | Turn |
|---|---:|---:|---:|---:|
| Perris | 13.45 m | 60.70 m | 18.1% | 36.4° |
| Viewer 1083247 | 7.12 m | 67.13 m | 9.6% | 33.7° |

Moving each of six scan coordinates independently by −3, 0 or +3 px gives 729 cases. The turn spans 30.8–41.8°, including the current angle. The fraction spans 16.8–19.6%, excluding the current value. A uniform change of scale or rotation preserves that fraction. The evidence argues against copying the entire outline. These measurements compare a drawn insurance frontage to a modern footprint. They do not measure curb movement. Printing distortion, different line conventions and later alterations remain unbounded.

## Actual R1AM frames

I checked the five 1280 × 840 area images, orbit, enlarged Washington reference and paired corner photographs against the pinned R1AM reports (viewer index starts `e643df7a`). The projected bend is near (698,530), ending at (718,741). On each image I sampled 99 interior positions along the long reach, allowing two horizontal pixels and requiring both green and blue to exceed red by at least 24. Repeating 15 pixels left and right challenges nearby colored clutter.

| Image / record year | On | Left | Right |
|---|---:|---:|---:|
| 1924 / 1924 | 0 | 0 | 0 |
| 1924 / 2026 | 99 | 0 | 0 |
| 1951 / 2026 | 99 | 0 | 0 |
| 1996 / 2026 | 99 | 0 | 0 |
| 2024 / 2026 | 99 | 0 | 1 |

Switching records over 1924 adds the long cyan edge over several roof shapes. On 1951 the upper part is in deep shadow. Two square roof details and a large dark central shape in 1996 differ from the long narrow roofs on 1924. In 2024 shadow covers much of this frontage. The mixed-date orbit and enlarged 1895 Washington view with tracks and the paired hotel signs are useful context. They cannot supply the 1853 divisions or locate an 1811 obstruction. The screen test detects the overlay, not registration. The scene explicitly marks registration unaccepted and Washington stays withheld in all five plans.

## Gaps and replay

Both Ludlum and Ludlam searches with Bowery returned zero catalog matches. Four city finding-aid requests and the Library of Congress map query returned 403. No original petition, ward return or October 1812 map was recovered. Keep the [two October proceedings](R1AM_MANHATTAN.md) distinct and exclude the Delancey lease and waterfront dimensions. No separate tenant plan surfaced in the bounded 1975 title search. Brown remains excluded. No historical approval or release follows.

Run `python research/r1/fortieth/manhattan/replay.py RESTORE SCANS [RAW]` with Pillow, the R1AM restore containing Evidence/QA and apps/viewer, and the private an-manhattan directory of eight original US public-domain page JPEGs (1,912,786 bytes). Optional RAW checks the retained response cache by key. The companion public.py can refresh bounded public queries into a new empty directory. A preliminary invocation mistakenly repeated older public Queens queries and failed before these searches. The corrected run used a separate fresh directory. No prior results enter these observations.
