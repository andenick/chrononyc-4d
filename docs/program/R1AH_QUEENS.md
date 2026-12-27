# R1AH · Astoria · Two incompatible readings of 150 feet

**Keep 33-02 withheld in 1924.** The First Ward records provide stronger street identities and a dated paving sequence. A tempting apartment design on the adjacent road can be located on either side by the same nominal distance. Neither candidate identifies a building on block 623. All eleven observations remain open.

[Design](../../research/r1/thirtyfourth/queens/design.json) pinned the independent Fifth Avenue test, street limits and prior cards before retrieval. [Trace](../../research/r1/thirtyfourth/queens/trace.csv) identifies the inspected page, exact locator and SHA-256 for each observation. [Receipts](../../research/r1/thirtyfourth/queens/receipts.json) include bounded negative requests and dates. An over-limit response with a null digest supplies no evidence. The 1908–1920 US publications are public domain by publication date in the US. Scans were used privately for visual inspection. No scans or personal records are included. Modern checks use published NYC municipal facts under NYC Open Data terms.

## Street sequence

I read the printed columns in the *Record and Guide* against the later Queens [CP417 sheet](https://nycdcp-dcm-alteration-maps.nyc3.digitaloceanspaces.com/cp417.pdf), section 316, 1938 mapping effective September 1947. These are separate dates. The current western and eastern edges of 623 run along 33 and 34 Streets. The following cross-checks require the First Ward, parallel streets and segment limits together.

- 14 November 1908, p945, List 158 no. 8 pairs Fourth Avenue with Rapelje **Street**. The 21 November p993 List 149 no. 2 sewer notice places Briell separately between the same Broadway and Graham limits. The 6 June p1093 List 9956 no. 6 grading and flagging notice pairs Fifth Avenue with Briell. Their order supports Fourth at 33 Street and Fifth at 34 Street. Preserve the printed street suffix. These proposed assessments establish no service connection, pipe route, or completion date. Graham is a distinct limit.
- 11 January 1913 p90, Hopkins Avenue group, covers both sides of Jamaica Avenue from Boulevard to Steinway with a half-block provision at intersections. A separate Van Alst segment runs Broadway to Jamaica. A match on termini alone would misidentify the road. The IA page-number requests for folios 89 and 90 showed Bronx conveyances in a different issue. Use Columbia image 00000136.
- 6 September 1919 p301, left column just before Ridgewood, describes Fourth from Broadway to Jamaica as **future** paving. The preceding asphalt-block reference belongs to Boulevard and the $2 million program spans the borough. The R1AG Queens Borough President report for 1920 pp19–20 subsequently records sheet asphalt and $22,149.95, LP 1257, map 696. This corroborates a project sequence, without assigning a curb, sidewalk, precise work day or 1924 pavement shape.

The assessment map and lot schedule remain missing. Internet Archive catalog search for “assessment map” with Queens, and Columbia searches for “List 696” with Queens and “assessment” with “1257”, “First Ward” and Broadway returned no indexed matches. NYC Tax Commission assessment actions describe a different administrative process. Recover the original map, both street profiles and affected parcel schedule before applying any assessment clause to 623.

## Adjacent street counterexample

[25 October 1913, p784](https://archive.org/download/realestaterecord92newy/page/784_w1200.jpg), middle column Queens, shows a contemplated four-story brick and stone apartment. The page reads “north side” of Briell and 150 ft north of Jamaica. The image resolves OCR “1.50” but the wording fails to choose east or west. Columbia and IA reproduce the same publication. This was a design before bids.

[Section](../../research/r1/thirtyfourth/queens/section.csv) compares the published DOF face dimensions with chords between projected lot-line endpoints in EPSG:32618, metres rotated to the current avenue axis for display. The origin for each distance is its own side's corner. These are grid chords, without ground-scale adjustment or historical subdivision assumptions.

| Side of modern 34 Street | Nominal run north in feet | Chord in feet | Next lot | PLUTO year and floors |
|---|---|---:|---|---|
| West, block 625 | 55.1 + 44.9 + 25 + 25 = 150 | 150.549 | 79 · 30-84 | 1921 · 5 |
| East, block 626 | 105 + 25 + 20 = 150 | 152.508 | 11 · 30-85 | 1920 · 3 |

The only four-floor west candidate in the sampled run, lot 82, spans 100–125 ft nominally. A change of design, subdivision or abandonment could explain the conflict. Require a prewar subdivision survey and approved job before connecting addresses. PLUTO's two filter forms return identical records and count once.

At 33-02 on 623, lot 38, the **85 ft** face along 33 Street spans **89.306 ft** between grid endpoints. PLUTO depth is 85 ft for the lot and 70 ft for the building. The 20 ft frontage on 31 Avenue runs across this axis. The three sampled faces south along 33 Street total 125.2 ft nominally. Extrapolating the Briell proposal here would change street and direction.

## Independent photograph and area check

[Queens Chamber of Commerce, 1920, pp73–74](https://archive.org/download/queensboroughnew02cham/page/74_w1200.jpg), Library of Congress copy, gives an independent negative control. The lower photograph of Broadway and Second Avenue shows covered elevated platform, supporting posts, diagonal stairs and bare branches. Date of exposure and oblique camera position are unknown. The R1V modern Broadway station R05 at local (−303.70, −199.42) lies about 363 m from the target and beyond the western edge of the review window. The image cannot authorize elevated structures here. Page 73 separates completion by January 1915 from an idle interval until February 1917. The six printed station rows sum to 306,118, 445,500, 535,800 and 670,000 across the four monthly columns. January 1920 Broadway and Grand Avenue ticket counts do not locate pedestrian approaches.

I compared R1AG areas-c, links-c and field-c visually. The withheld 1924 plan and the split overlay show a pale band crossing the modern polygon. Shadow in 1951, a smaller displacement in 1996 and paint visible in 2024 cannot date an earlier curb. At 320 px the enlarged report shows Fourth and ditto marks but reading both endpoints and amount requires panning. Desktop permits checking the preceding line. The earlier diagrams match the field cards. [Legacy](../../research/r1/thirtyfourth/queens/legacy.csv) links five exact older observations to dated numeric rows. Its hashes identify the **displayed cards**. Street.png shows the near strip only. Median east offsets are about 10 m for both station groups. The zero-shift band overlaps 78.604 m² of 33-02 and none of 33-04. At −2 m neither centroid falls inside. On cross.png the held local correction improves the 1924 target but loses to the mean at Broadway, and worsens the 1996 target from 1.4 to 3.3 m. No shift was applied.

## Replay

From the repository with the pinned private R1AG QA, CP417 and local receipts available, run

```sh
R=research/r1/thirtyfourth/queens
.venv/bin/python -B "$R/replay.py" /workspace/scratch
```

The script checks bytes of all retained sources and 37 frames, recomputes the section, ticket arithmetic and legacy joins, and compares generated records byte for byte. For a fresh public-source cache use public.py with a separate scratch parent. Dynamic municipal data may change. A hash mismatch requires a new review. No app or register approvals follow from these checks.
