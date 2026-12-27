# R1AO · Independent check of the Union Square frontage

**Keep the historical line and Washington withheld.** The number 6 division lines agree approximately across two printed plans. The most important false match is on the same plate. Bromley repeats **both 870 and 871 immediately east**. The Academy of Music parcel group also carries 870. A lookup on the pair alone fails.

## Distinguishing the alternatives

I checked all 20 [citations](../../research/r1/fortyfirst/manhattan/trace.csv) against their 11 SHA-named JPEGs and visually read the pages. For the small numerals I also read the 4901 × 3368 Bromley derivative in the [receipts](../../research/r1/fortyfirst/manhattan/receipts.json), key `a22_2550`, SHA-256 `15832883a32e849522996eba4e02bf63ee4d4bbbaf552b2e609d5d96884ab3ed`. This is another rendering of the same plate.

* Follow the 14th and 15th Street lines across the sheets. Perris identifies Irving Place east of the diagonal, with the Opera House in the next group. The oval, the short reach at the head of the diagonal, Union Sq Hotel and Saving Bank distinguish the correct facing corners on Bromley plate 14. The adjacent straight frontage by the Academy fails. In the larger scan compare the two pairs within x2980–4190 and y2600–3190. The corresponding intersections read **41.2** and **38.8**. The key gives elevations above high tide. Neither is a modern pavement observation or a legal lot boundary.
* The other bank on the diagonal reads Union Sq Bank. Swapping it with Saving Bank would place the control on the hotel side of 15th. The neighboring 8 is legible on Perris. On Bromley the corresponding band carries bank lettering but I cannot affirm a separate exterior 8 from the retained image. I used the visible 12 as an extra diagnostic. The road legend differentiates blue old farm lines from old water courses. The Bloomingdale Road label and blue pair do not prove a drain.
* The Knight pages support winter recreation and an estimate of sleighs encountered. The phrase splits across pp. 55–56. The bridge payment appears later on the next trip. Jenkins abbreviates that account. His orchard passage attributes a different observation to Dunlap. The procession order and Riker's map distinguish the Bull’s Head from the Tea-Water Pump. Bayles names stage destinations without dating a pickup there on the procession day. No route stop or local planting follows.

## Rechecking the numbered division

I straightened just the diagonal into a horizontal strip and inspected the strokes bounding each number. This uses the [original line endpoints](../../research/r1/fortyfirst/manhattan/replay.py) but measures the edges separately from the midpoint picks. For the larger Bromley image I read the three corners as (3089,2899), (3089,2931), (3211,3111). Ratios are fractions of the **whole** bend starting at 15th. No fit to the app.

| Source | Division 6 edges, per thousand | Center | Division 12 center |
|---|---:|---:|---:|
| Perris | 693–795 | 74.4% | 43.35% |
| Bromley retained | 682–787 | 73.45% | 43.10% |
| Bromley larger | 678–779 | 72.85% | 42.65% |

**Reproduction.** Let u be the short length, v the long length, s = (u + v)/1000, B the turn, and (x,y) the unit vector along the diagonal toward 14th. Using Pillow L and bicubic affine resampling, output column i and row j sample B + (x,y)(si − u) + (y,−x)s(120 − j). Average rows 22 through 114. Take the darkest column in each half-open interval [n−25,n+25) for n = 382, 480, 690, 790. The first pair bounds 12 and the second pair bounds 6. Raw decimals are computational results, with no corresponding survey precision.

On rechecking rows 92–107 the retained Bromley 12 center moves to 44.5%. Nearby lettering and the limits of the search windows can attract minima. The number 6 result remains near 73–74% across the wider strips. The scans share drawing conventions and potentially source material. The two turn estimates differ nominally, but the published perturbation ranges overlap. The modern outline’s much shorter first reach fails the Perris proportion check. These tests cannot establish survival, a deed line or a change in curb geometry.

## Actual R1AO frames

I checked all five fresh `pack/QA/areas/union_square-*.jpg` against the new area report (index `5baad644e24d0807e2d0b070e740857d79a928b81b698f832e3effd4daab5bc0`). All five hashes also match the earlier restored frames. Washington remains withheld in each. At the frontage, the matched 1924 frame lacks the later outline. The other 1924 frame groups several roof tones and shapes within one cyan boundary. The white stripe higher up persists in both. The 1951 edge is blurred. The 1996 pale mass with deep shadows and the dark 2024 roof show no legible historic division.

As a separate pixel test I joined (708.8,509.8), (698.2,529.6), (718.2,740.7). For each segment I sampled integer rows from the rounded first y plus two through the rounded last y minus two. At rounded interpolated x or one pixel either side, require both green and blue to exceed red by at least 24. The matched frame gave 0/17 and 0/208. The four mixed frames each gave 17/17 and 208/208. Moving 15 pixels left gave zeros. Moving right gave 3, 3, 2, 3 on the short segment in year order and zeros on the long. Raising the threshold to 40 left 12–15 short hits and 180–194 long hits. This detects overlay paint. A date-specific building, street tie or control for vertical registration would require independent evidence.

Independent review by the atlas lane. No historical acceptance, app change or new external retrieval.
