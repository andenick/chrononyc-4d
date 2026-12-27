# Independent check of the two pilot sites • R1AJ

**One image interpretation corrected. Both sites remain open.** This is an agent review of the local evidence, not human approval, a survey or a release. I checked [the pilot study](R1AJ_PILOTS.md) against the retained scans, municipal extracts and actual QA frames. I knew the earlier Arch study. I marked the new Eagle edges before reading the pilot observer’s marks. These are separate readings of the same reproduction.

## Brooklyn • What the picture supports

The upper view on printed p.194 of the [1893 Eagle volume](https://archive.org/download/eaglebrooklynrec01howa/page/n368_w1100.jpg) shows a plain crown, a visible return inside the right passage, and an almost vanishing left outline. The imprint dates the publication. The exposure, viewpoint and possible retouching remain unresolved. I used the native 1152 × 1655 image, SHA-256 starting `0fd51519301a`, rechecked the contrast near y465–489 and compared rows just below. All coordinates here are approximate pixels from top left.

* **Disputed count.** The earlier V text and the four frozen shaft marks conflated panel centers (x295, 336, 716, 752) with projecting members. Circles occupy two panel bays on each visible pier face. I see three apparent uprights around them near x270, 311, 353 and x697, 735, 773. The left group is especially pale.
* In the upright 1894 Parks plate (`b57e82d1ff2d`, 90° counterclockwise), inspect x1350 y1240 w720 h200 at native resolution. Three light, capped members bracket two dark bays per pier near x1418, 1465, 1511 and x1908, 1957, 2004. **Two separate freestanding shafts dominate the foreground** outside the Arch. Counting them as engaged members would mix two structures. The later entrance view with four crowned columns and shelters is a third observation. LP-0821 describes medallions between engaged columns. The two visible bays give no count of the complete ornament program.
* W corrects the guide to two panels and three apparent shafts. The rejected reading survives in the study history. The schematic mesh still has only one dominant projecting upright per flank and lacks panel detail. The 1901 crown consists of geometric proxies. The Eagle’s incomplete decoration and October 21 account cannot date individual installations. Its marble wording also conflicts with granite in Parks 1463 and LP-0821. Taft distinguishes the pier groups from the quadriga and locates Horse Tamers at another entrance.

### Independent apparent width

At roughly y480 I read left outside, left inside, far clear right and right outside as x254, 400, 612, 779. The flanks differ by 21 px (146 versus 167). The clear gap occupies 212/525 = **0.4038**. My visual brackets [246–262, 397–403, 608–616, 776–782] permit 205/536 to 219/514, approximately **0.382–0.426**. The pilot’s y500 result 0.40535 falls inside. These are subjective edge choices, without a perspective correction or confidence model. The much wider ±12 px pilot challenge includes the catalog ratio 35/80 = 0.4375 and both displayed fractions. The opening and exterior planes differ. No resizing follows.

I independently read the 12 native PNGs in `QA/final/{facade,eagle}` for 1892 → 1901 → 1892 at two widths. All match their respective report canvas digests. In each column take median red minus blue over the seven rows centered on floor(0.55 × canvas height), then the four transitions above 12. Cutoffs 10 and 16 give the same edges across all dates.

| Native canvas | Four x transitions | Clear fraction |
|---|---|---:|
| 932 × 783 | 318, 400, 532, 614 | 132/296 = 0.44595 |
| 390 × 408 | 133, 168, 222, 257 | 54/124 = 0.43548 |

As a negative, move to 0.645 height on desktop. Base projections widen the span to 326 px, giving 0.40491, deceptively close to the print. On the phone the same row misses the masonry altogether. Keep the straight wall test. The orthographic view, rounded raster edges and explicitly labeled 1924 background cannot support a period camera, scale, landing alignment or shadow solution. I did not independently recalculate airborne survey spans.

The reservoir plan’s connecting pipe is distinct from an approach path. The 1896 Parks text describes two railroads moving tracks and a fifteen-foot concrete sidewalk serving as a landing between Vanderbilt and Flatbush. The passage gives no exact alignment for an east extension. The 1924 through 2024 QA aerials show the center island and curved approaches with changing shadow and canopy. I cannot identify individual engaged shafts or a trolley landing from these pixels.

## Bronx • Address and street controls

The three original Record & Guide crops agree on the distinction. The 1916 index associates the southwest corner with 1510 Boston Road. The 1919 conveyance explicitly reaches Boston Road No. 1510 from 1533–5 Charlotte and mentions a five-story brick tenement and stores. In the 1921 crop the $75,000 extension for 1500 Boston starts below the Bolton Avenue entry. Both Boston numbers share block 2966. These pages neither merge the properties nor locate a party line on an orthophoto.

Joining the 72 retained ACRIS legals to 71 master rows solely by document ID reproduced all seven pre-1990 DEED entries. Two 1978 lot 17 records omit addresses. FT_2440000570644 identifies 1500 on lot 17 (1982 document, 1983 recording). The two 1985 pairs identify 1510 on 23 and 1565 Charlotte on 32. The pairs share respective document dates. Separate record IDs cannot count as independent histories of the buildings. On the paired 1924 captures the modern selection is withheld with period records and becomes visible with 2026 records. The 1951 dark patch and later bright roof do not resolve the early subdivision.

I checked the pilot [source receipts](../../research/r1/thirtysixth/pilots/receipts.json) against the retained DOT and DEP extracts, including these traps.

* S-056691 lists two 1958 sanitation offsets. The 1973 S-265725 and 1991 S-874677 endpoint distances are about 219.5 and 217.9 ft. Projecting the three paired coordinate differences onto a unit normal of the first line gives 29.14, 29.48 and 30.74 ft in magnitude. Similar spacing cannot transfer pole locations across sides E and N. Opposite curbs and coordinate assignment changes remain plausible.
* S-265361 carries a later revision in its description. SC736882 has three faces at a single coordinate. Neither supplies three verified pole sites or an earlier rail alignment.
* C-866846 specifies 11 am–1 pm school days at Crotona Park East in 1990. A repeat legend with no coordinate cannot move that restriction to the segment south of Boston Road.
* The basin complaint from September 2020 to November 2023 and the 2023 duplicate notice lack a unique linking key to each other or the schoolyard. Administrative closure does not identify a surveyed drain.

## Release check and residual usability

I checked the eight pilot archive image digests across V and W. In `ChronoNYC-R1AJ/QA/final`, the W index starts `6748ffa68b44` and Atlas starts `957a081aad19`. I compared bytes across the ten pilot area views, 64 Atlas frames, 67 shelf frames and twelve façade JPEG/PNG files. The area views and façade files stayed identical. Eight Atlas and six shelf JPEGs changed. Visual checks focused on the plates, changed views, street crops and 1892/1901 comparison, including the added Eagle pairing. I did not inspect every line of the long scrolling registers. The 106 Bronx and 112 Brooklyn notes describe observations against 120 questions per site. Those counts cannot measure completion.

The revised desktop shelf and Atlas identify the panel pattern correctly. The 320 and 390 shelf enlargements open to a partial image with the clearer right pier offscreen. The 320 Atlas zoom shows the pan cue. The 390 Bronx mortgage enlargement similarly crops the street name at the left. The fitted page preserves context, but comparing both faces at reading scale requires panning. A centered detail preset or visible pan instruction in the shelf would help. The shelf report records no layout overflow on the 67 pilot frames. Static captures do not establish touch usability. Keep the geometry, date, transit and public release holds.
