# Astoria • A street-width discrepancy at 33-02

**Keep the 1924 selection withheld.** At 33 Street south of 31 Avenue the apparent 1924 light band runs about ten metres east of the modern mapped street center, almost one road width. The offset persists down the block. Seeing that band under today's building outline cannot establish the lot was vacant. There is no basis here to translate the image or date a building.

## Frozen comparison

[Design, base 4603437](../../research/r1/thirtieth/queens/design.json) separates the first five profiles from the distal check. The R1AC discrepancy was known. This is a spatial challenge within one image, with no blind replication or fitted points. [Hand observations](../../research/r1/thirtieth/queens/marks.csv) preceded comparison calculations. Using [segment 24511](../../research/r1/thirteenth/atlas/plan.json), rotate projected scene metres about the crossing (UTM 18N 590995.434, 4513072.060). Stations increase south along 33 Street and transverse distance increases to street-grid east. Read repeated nearest source pixels every five metres along the road. Mark both apparent edges to whole metres. Ignore the separate, narrower light line near +18 m. The interrupted west edge at 35–40 m is tentative. Omit incomplete pairs at 45 and 100 m.

| Station range | Complete pairs | 1924 band midpoint minus 2022 roadbed midpoint |
|---|---:|---|
| 20–40 m target | 5 | median +9.992 m, range +9.982 to +10.502 |
| 45–100 m check | 10 | median +9.966 m, range +9.935 to +10.893 |

Decimal digits reproduce the geometry arithmetic only. The image marks are approximate and strongly correlated. The app's 12.748 m area road RMSE measures something different. Possible explanations include registration error, historical relocation, walk or pavement contrast and shadow. No independent dated ground monument was recovered.

## Map and footprint controls

[Stations](../../research/r1/thirtieth/queens/stations.csv) use NYC OTI planimetrics. Roadbed SOURCE_ID by edition is 10350003420 (2008), 10350002512 (2012), 10350002498 (2016 and 2022). The 2008 and 2022 limits repeat to the reported millimetre. At station 25 m they span −5.322 to +5.327 m. The 2022 curb pair 10225002451/10225007060 and pavement edge pair 10226002596/10226005819 repeat those limits. Sidewalks 10380001567 and 10380001561 reach approximately −9.98 and +9.59 m respectively. Treat them as one correlated family. Four initial HTTP 400 responses on layer zero were resolved using the service indexes for 2022 layers 20, 4, 14 and 22.

[Challenge](../../research/r1/thirtieth/queens/challenge.csv) uses only the 20–40 m portion for area comparisons. BIN 4008898 (33-02, BBL 4006230038) has center (+13.807, 25.435). The band covers 78.604 of 112.896 m² there, 69.6%. The 33-04 neighbor 4008899 (+19.255, 22.274) has zero of 55.576 m² covered. West control 4008438 has zero of 136.670. North 4009053 is outside this station window. None intersects the modern roadbed by area. An initial double origin subtraction for local polygons produced implausible coordinates. Removing it restored scene-scale centroids, now guarded in replay.

Moving the band alone by ±0.5 m (roughly a pixel) gives 69.415–87.794 m² for 33-02. At ±2 m this becomes 41.854–112.896 m². The west perturbation excludes its center, the east one includes 1.734 m² of 33-04 but misses that center. These are sensitivity tests only.

## Independent acquisition and archive challenge

[First returns](../../research/r1/thirtieth/queens/laser.csv) from [NOAA OCM nodes](../../research/r1/thirteenth/atlas/nodes.json) provide a cross-check on the modern interpretation. Compare −4 to +4 m against +6 to +14 m. In 2014 (4920) the target's class 2 fractions were 17.9% of 659 and 12.0% of 686. In 2017 (9306) they were 20.2% of 2,376 and 7.1% of 2,408. The narrower +11 to +14 m strip had 2.7% and 0.3%. But distal rank reverses for both dates (14.3 versus 16.1%, 12.2 versus 13.7%). Canopy, vehicles and structures confound classification. Median elevations include non-ground returns. Modern acquisition and approximate horizontal datum correspondence cannot anchor the historic image.

[BSA index f72e-3i4c](../../research/r1/thirtieth/queens/bsa.csv) yielded zero unpadded block hits, seven padded hits, zero direct queried BIN/BBL matches. 661-17-BZ and 739-22-S list 25-34 to 25-38 33rd St, 00620 lot 66. 550-20-S lists 47-44 31st Street. 343-19-BZ gives Jamaica Ave., Plank Road without a block or lot. None identifies this corner. Even 00623 returns Clinton St and Rockaway Beach Boulevard under 465-41-A and 864-41-BZ. Index addresses could reflect later cataloging. Absence does not establish demolition or construction. The bounded Internet Archive 1880–1925 titles returned no demonstrated match at the crossing. Seek an original dimensioned street plan tied to lots and two surviving survey marks, then reserve other independent checks before any fit.

## Actual compact viewer

Inspected the five Astoria R1AC QA/final-areas captures against the source grids. With 1924 imagery and 1924 records the selected outline disappears and selection reads withheld. With 2026 records on the same image the orange outline crosses the band diagonally on screen and the two years are distinguished. The 1951 overlay covers a dark corner beside small light patches. A broad bright strip roughly 10–18 m west of the modern axis could be a lit edge alongside shadow. It cannot safely identify the same surface or separate adjoining roof volumes. In 1996 light roof patches continue across much of the row with a visible lateral discrepancy. In 2024 crosswalks and cars clarify the street side but do not date doors or party walls. Replay verifies capture hashes and selected record 5zhs-2jue-212751-0. All nine review cells remain open, including five previously without observations.

## Replay and rights

[Receipts](../../research/r1/thirtieth/queens/receipts.json) give exact public requests, UTC, hashes and failures. Use municipal factual measurements and catalog metadata for private evaluation. No external imagery is embedded in the original 1440 × 820 diagram Street.png (SHA-256 7c95852f1ec3f83f68d8ae5da327365b6e7185154605f5bd9cfe659b0638aff8). No republication approval. From repository root with pinned R1AB compact pack, R1AC captures and R1M caches available, the public retrieval step reuses locally stored responses. Changed upstream bytes fail the check.

```sh
R=research/r1/thirtieth/queens
S=/workspace/scratch
.venv/bin/python -B "$R/public.py" "$S"
.venv/bin/python -B "$R/trace.py" "$S"
.venv/bin/python -B "$R/figure.py" "$S"
PYTHONPATH="$S/r1h-atlas/lib" .venv/bin/python -B "$R/returns.py" "$S"
for name in stations challenge bsa laser; do cmp "$R/$name.csv" "$S/r1ad-queens/$name.csv"; done
```

## Independent candidate B check

Inspected and hash-checked all six Astoria clocks-b and five areas-b frames from launcher b231659f. At 320, 390 and 1280 px the selected 33-02 outline disappears for 1924 records. Switching to 2026 adds the orange outline over the pale band with the explicit 102-year difference. Both buttons, the subject and the caution remain readable, including at 320 px where the original 12.748 m area mismatch is below the first screen. The 1951, 1996 and 2024 images show the correct 75, 30 and 2 year gaps to 2026. Across all five area frames the camera state and decoded RGB target region (columns 0–899, rows 195–759) match R1AC exactly. Dark shapes in 1951 and the clearer recent roof row still cannot date the corner. No visual regression seen. Keep the local ten-metre discrepancy distinct from the area RMSE.

## Final independent review • candidate C

Signed by Atlas, automated reviewer, 2026-12-27 UTC. This is a visual QA record only. I checked six clocks-c and five areas-c Astoria frames and their hashes for launcher 77dc5b7b. All five camera states and the same RGB regions still match R1AC. The unresolved build year, selected record date and 102-year difference now read clearly at 320, 390 and 1280 px. The local ten-metre warning is visible at all three widths. At 320 × 640 the last word “uncertain” in the curb caution still requires a short scroll. It is visible at 320 × 660 in the assembled edition. Later aerials retain a note explicitly labelled 1924.

I also checked all six Astoria map, Fit and Enlarge frames at 1280 and 320 px in QA/book-final. Explore.html (25f1d5e0) embeds the exact Street.png bytes once. Desktop Fit shows both centers, the west-shift challenge and attribution. At 320 px Fit is an overview with very small text. Enlarge opens at the upper left, showing the western control first. The reader must scroll right to see 33-02 and 33-04 and farther to read the challenge. The container permits scrolling, but these captures do not test the gesture. Keep the warning in ordinary text outside the image. A mobile improvement would center enlargement on 33-02. No geometry correction or historical clearance follows from the diagram.
