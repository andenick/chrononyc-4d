# R1AN · Independent Manhattan page and alignment review

**The modern west face would turn almost exactly at the wrong historical division.** Holding both street ends fixed sends the present bend to the line between 18 and 16. The Perris frontage continues straight there and turns one division later, between 16 and 14. Keep the historical division marks separate from BIN 1083247. No date, height, footprint, camera or registration change is warranted.

## Test against the original ink

I read the [sheet 52 west image](https://archive.org/download/ldpd_11894524_004/page/n28_w1400.jpg) at original resolution and enlarged the strip x520–830, y1110–1580. The facing leaf n29 bears 52. East 15th is at the top, 14th at the bottom. The exterior is vertical past the division at y1202. In the small irregularity by the next division, the outer edge and the inset return differ by several pixels. I see 18, 16, 14, 12, 10, 8, 6, 4, 2 in that order, with a green wash at 6. The broad ruler reads zero to 300 ft over approximately 571 pixels. The fine subdivisions to the left run backward from zero. Including them would inflate the calibration length.

I used the [reported picks](R1AN_MANHATTAN.md), then tested an independent reading of the bend and a deliberately incorrect alternative. The other two points are (555,1157) and (780,1546). The current vertices 14, 11 and 7 of the first exterior ring of 10 Union Square East are (53.0012, −69.8688), (49.6278, −76.1394) and (56.0052, −142.9696) in scene metres. For reproduction, reverse the sign of scene Y to agree with downward scan Y. Treat point pairs as complex numbers. Given historical endpoints A and C and current endpoints a and c, predict the scan location of current vertex b by `A + (b − a) × (C − A) / (c − a)`. This maps the two endpoints exactly by translation, rotation and uniform scale. It reserves the bend for comparison.

| Bend interpretation | Scan pixels | Short fraction | Turn | Miss in scan pixels | Miss in scene m |
|---|---:|---:|---:|---:|---:|
| Published study pick | 555, 1241 | 18.14% | 36.42° | 40.27 | 6.56 |
| Sloping ink extrapolated to vertical | 555, 1238 | 17.52% | 36.15° | 37.27 | 6.07 |
| Wrong division between 18 and 16 | 555, 1202 | 9.87% | 33.19° | 1.34 | 0.22 |
| Modern equivalent | 554.55, 1200.73 | 9.59% | 33.73° | — | — |

For the second row, on n28 I took the median x of pixels darker than 168 in Pillow grayscale for each scan row from 1250 through 1534. I searched from −8 through +7 pixels around the rounded trial line `555 + (y − 1238) × 225 / 308`. Among 240 usable rows the least-squares fit was `x = 0.73147y − 350.813`. It intersects x555 at y1238.34. This is a sensitivity test anchored to the same plate, with prior knowledge of the published picks. The wrong division is a useful false positive because its fraction and turn look convincing even though the ink rules it out. An unrestricted affine transformation could force all three points into agreement. Neither the table nor the printed scale establishes that the historical building line, current wall and curb share endpoints. The misses are comparison distances only.

## Source checks

I visually checked the eight retained JPEGs. The [16 locators](../../research/r1/fortieth/manhattan/trace.csv), URL and SHA-256 pairs agree with receipts, the built site catalog and the embedded reader images. All nine notes remain open. I agree with the [scope assignments](../../research/r1/fortieth/manhattan/scope.csv), subject to these limits.

* **Two district readings.** Blunt p37 gives the Bowery road's approximate breadth and terminus. Hooker's 1817 title and tapering geometry are legible, though the upper edge cuts off the wider road system. The map and guide share a publication. Neither supplies a measured 130-foot width at the wedge.
* **Four site readings.** Burr n264 shows Union Place and the rail line curving by it, with Madison Square separately labeled. The faint 1837 map imprint agrees with the Disturnell copyright leaf in the local cache. The catalog's 1833 series date is unsuitable for this sheet. Do not infer service or construction. The two Perris readings refer to the 1853 printed frontage and turn. Nine numbers do not establish nine buildings or entrances.
* **Three rejected transfers.** Page 228 specifically ties the garden change to Lafayette Place. Proximity to the junction does not identify the reserve. Gramercy Park on n34 is separate from the oval Union Park on the index. On n1, read the upper left of the **reference box at the bottom of the page**. Its dots distinguish classes. Enlarging the legend is essential. No floor count follows.

## Actual app and display limits

The R1AN build index begins `623b622a`. Its Union Square scene begins `d610fe12`, identical to the restored R1AM scene. All five Manhattan plan frames in `pack/QA/areas` match the new report and earlier frame bytes. I inspected those images and five narrow reader captures (02, 06, 07, 14 and 15, first citation). The full-page scans fit, but the street numbers, rail lettering and class dots cannot reliably be read in the thumbnails. The 1924 comparison above each scan remains context. I did not exercise zoom or physical devices.

I also challenged **both** projected reaches. Their screen coordinates are (708.8,509.8), (698.2,529.6), (718.3,740.7). For each projected length L I sampled indices 2 through floor(L) − 2 inclusive at fractions i / floor(L), rounded to pixels. I allowed one horizontal pixel and required both green and blue to exceed red by 24. The matched 1924 frame gave 0/19 and 0/209, while all four 2026 overlays gave 19/19 and 209/209. Moving eight pixels left cleared both tests. Moving right produced 2–4 short-reach hits and up to 10 long-reach hits. Color alone is imperfect. The long line crosses multiple pale roofs in 1924, overlays deep shadow in the 1951 photo and follows differently lit masses in 1996 and 2024. Washington stays withheld. These checks verify overlay placement in saved frames only. Independent survey ties, original dates and legal boundaries remain unresolved.

Independent archival review · 2026-12-27 UTC
