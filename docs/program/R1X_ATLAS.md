# R1X · Identity and year boundaries in Union Square and Astoria

Private study of the R1W pack and viewer predicates at `3a43dfa`. All seven coverage rows remain open. This audit changes no runtime files, source geometry, approvals, publication status or historical registration. The final section checks the separate viewer revision. The negative tests in `design.json` precede comparison. The extra 2006–12 series follows the municipal findings and is exploratory.

## Inventory and dates

Rerunning R1E against both delivered scene files reproduces all 1,307 inventory rows and all 248 linked pairs. Source geometry, ID, epoch fields and attribution agree for 313 MN and 799 QN scene records with the documented address correction for 4430932. The separate index retains 142 and 41 more IDs with matching source codes. Its paths were not retested. Twelve Manhattan entrances remain excluded. Preserve these distinctions in search.

The test evaluates both TypeScript predicates at January 1 and December 31 for 1800–2026 plus December 25, 26 and 27 in 2026, totaling 508,184 record/date combinations per predicate. This checks membership only. Missing height, masks and rendering can still prevent display. The comparison rule uses strict annual interiors, eight R1E holds, the bank extension through 1955 and a single modern snapshot. Findings apply to the pinned code before corrections.

* The linked predicate admits **eight undated and three same-year buildings** on all four non-snapshot dates tested in 2026. The raw predicate additionally admits nine Manhattan monuments on those four dates. The linked guard removes those points. Context already uses the exact date. Restrict the latest exception to December 26. An undated current building is never evidence for January.
* Of 87 cross-period intersections above 0.01 m², seven retain simultaneous membership at some sampled date. Largest intersection over union (IoU) is 0.017425. No high-overlap pair survives the existing holds at the sampled boundaries. Same-layer checks yield 17 MN and nine QN intersections. Two former MN 446850 parts coincide across 173.35 m² but one lacks an end. The 10.46 m² former overlap involving 1085790 loses its candidate shared years under the hold. The largest current overlap is 2.18 m² between parts 1294221 and 966213. Keep separate IDs and flag close picking. Full lists and row field order are in the scripts.
* The three MN 1800 records enter in 1801 under a literal annual rule. Parks n8q6-i44s M089-BLG0084 explicitly describes BIN 1090084 as a newsstand. Its DOITT 1260389 link repeats the same year and the same 24.954 m² site under the park's 69 E17 label. This is dependent evidence. Withhold this backcast, the 30 E13 BIN 1009384 proxy and unnumbered former 222613 (end 2008) pending independent dating. Preserve current entries only for inventory.

## Municipal evidence

The two targeted NYC Open Data passes used 31 and 101 BINs with overlap between lists. AP and XAP use uf93-f8nk, JOB and XJOB use DOB ic3t-wcy2, CERT and XCERT use DOB NOW pkdm-hqz6, HOUS and XHOUS use DCP br6q-ssj3. The detailed records below distinguish a new building (NB), demolition (DM), signoff, permit, initial certificate and renewal. The old and new building identifiers, borough-block-lot numbers and job identifiers are distinct keys. Query dates are retrieval times. A result missing from these restricted queries carries no negative weight.

## Identity challenges and visual negatives

The private comparison uses each current centroid and a 94 m north-up square from the pack in 1924, 1951, 1996 and 2024. The orange current ring appears on 2024 alone. Nineteen sets inspected. Black padding is outside coverage. No historic warp or inferred occupancy. Years identify mosaic labels.

|Area|BIN|Prior assumption|Municipal test|Visual challenge|Failure risk|Disposition|Next evidence|
|---|---|---|---|---|---|---|---|
|MN|1084649|2026 build|AP 5186405 at 7 W17 shares scene lot and 45.61 m height with 1015420|Bright narrow strip in 2024 beside dark block edge|Subdivision read as creation|Snapshot only|Subdivision plan|
|MN|1091051|14 E16|AP 5212040 and job 121206408 support 16 E16|1996 narrow roofs and irregular 2024 surfaces|Identity conflation|Show both labels|Job site plan|
|MN|1085790|126 E14|AP 138 and 140 E14 plus 133 E13|1996 dark rectangle beside vehicles replaced by broader pale complex|Wrong frontage|Keep 2000–03 hold|Filed lots|
|MN|1090084|1800|Parks newsstand|1924 light path and 1996 canopy cannot establish survival|Invented continuity|Inventory only|Kiosk installation|
|QN|4538648 group|One label|Three jobs below|Adjacent pale strips in 2024 versus dark roof rows in 1996|Merged buildings|Separate records|Lot history|
|QN|4626046|January 2026|Two BINs on one job|2024 dark patch below bright neighbor|Early attribution|Snapshot only|As-built survey|
|QN|4625229|January 2026|December certificate|2024 small corner surfaces cross current ring|Predecessor swap|Snapshot only|Demolition plan|
|QN|4008539|Same BIN|DM 410221629 at 30-47 in 2009 and NB 410223137 at 30-45 signed October 2011|White strip among close neighbors|Address swap|Former 2010–11 has zero strict interior|Numbering diagram|

Old 1015420 IoU is 0.927079 with current 1015420, zero with 1084649 and 0.834868 with their union. Reject simply treating the second as a cutout. Old 1016077 overlaps 1091051 at 0.895386. Job 121206408 appears under both identifiers, permitted September 2022 with DCP completion December 2024. Demolition job 123923102 signed May 2023 under 1016077 cannot date clearance to a day. Job 101880243 signed February 2004 at 140 E14. Neither neighboring roof tone nor a shared lot resolves the discrepancy. 1090923 and 1017904 sit in deep street shadows, 1009384 and 1090822 on closely packed dark frontages. No finer date justified. White 1924 scan strips in the 1091051 and 1088551 windows add no evidence.

All three 37 Street records carry 31-34 and lot 4006497501. Address points 9115796, 9115797 and 9115795 separate 31-34, 31-36 and 31-38 respectively for 4538649, 4538650 and 4538648. DOB 402662016, 402662025 and 402662034 signed May 7, 10 and 11 in 2010. Despite 0.660677 IoU, former 4009868 has demolition 402667949 at 31-40 while 4538650 has 402667930 at 31-36. Preserve the ambiguity. Alteration signoffs 410232617 and 410017128 in 2012 cannot date undated 4007601 beside the elevated corridor or 4008591 at the window edge. Tiny 4609026 is indistinct among pale rear structures. The elevated deck near 4008475 is a competing dark edge.

Q00985440 initial certificate CO-000087984 on February 23, 2026 and April renewal use 4008494. August 20 renewal CO-000099644 uses 4626046. Lot and BBL also change. Q01098849 for 4625229 appears permitted in DCP 26Q2.1 and has initial CO-000103278 on December 10, 2026 in DOB NOW. A job chain does not date physical replacement.

## Independent intermediate layers

Twenty additional NYC OTI tiles at z18 cover three DCP lag cases. Compare the middle of each 128 px crop from 2006, 2008, 2010 and 2012. Pixel addressing uses scene UTM to Web Mercator. DCP incorporates DOB. Do not count these administrative feeds as independent imagery.

* 4007588 enters in 2006. A light transverse area south of the paired bright roofs gives way to a distinct dark segmented rectangle by 2008, recurring in 2010 and 2012. Job 401646402 completed January 4, 2010 and signed January 12. Reject exact 2006 form and the reversed former 2005–03 interval. A roof may precede completion.
* 4540107 enters in 2009. The mottled strip in 2006–08 resolves to a pale rectangular roof with darker detail by 2010. Job 402127970 signed April 29, 2010. Leave 2009 open.
* 1088551 enters in 2011. The 2008 interior appears dark between bright edges, 2010 has complex bright detail and 2012 a smoother pale area. Job 104915193 has DCP completion March 2012 and DOB signoff July 2014. No proof of final roof date. Avoid advancing or delaying automatically.

## Replay

From repository root with the private caches retained, viewer dependencies installed and Shapely 2, Pillow and pyproj available. Use a private output directory. JSON output should match comparison.json and boundaries.json. NYC Open Data query URLs, timestamps and digests are in receipts.json. OTI item IDs and URLs are in tiles.json, subject to [NYC terms](https://www.nyc.gov/home/terms-of-use.page). No raster redistribution.

```sh
R=research/r1/twentyfourth/atlas
S=/workspace/scratch
D="$S/r1x-atlas"
for f in LinkedPlan SceneDates TimelineHolds; do
  git show "3a43dfa:viewer/src/scene/$f.ts" > "$D/$f.ts"
done
node "$R/boundaries.mjs" "$S/r1w/viewer/pack" "$D" | diff - "$R/boundaries.json"
.venv/bin/python -B "$R/check.py" "$S" "$D" | diff - "$R/comparison.json"
```

## Independent check after the correction

I matched the final viewer index SHA-256 `89c96be47c87c92708dc508d1a3d7a89fc93b6dc2eddda0f5ee5e897814e21e2` against the capture log. The earlier index was `c3b3e75ff7cc8542a68bf4fc1974db18a16e152492102b9ccb7cb5af43d010af`. Both MN and QN scene JSON files are byte-identical between packs. I inspected 14 before and 22 final frames, including paired map centers, inspector details, both 390 px captures, the two totals panels and four reader views. No new browser session. The 36 image digests, independent date counts and point comparisons are in `final.json`.

* **MN.** The newsstand ring vanishes from the 1924 plan. The count falls from 208 to 205. Its inspector keeps the Parks code and explains the lot label. The December 26 filter restores the small ring northeast of a larger white circular feature on the 2024 layer. Do not interchange those features. With the January 1 filter over 1924, the old orange rectangles on 1084649 and 1090923 disappear. The positive control 1091051 remains highlighted with 16 East 16 Street and lot label 14. The overlay explicitly flags the different years. The 1924 white seam remains a gap.
* **QN.** Both adjacent 37 Street strips and the corner 4625229 disappear under January 1 and reappear under December 26. The 31-34 lot address remains identified as such on 31-38 and 31-36. The December 26 footprint of 4625229 still spans different tones on the 2024 corner. Neither the ring nor the certificate proves a matching 2024 roof.
* **Challenge to the numbering.** The apparent north-to-south sequence 31-34, 31-38, 31-36 prompted a fresh point-in-polygon check after inspection. The NYC Address Points geometry query in `locations.json` returns that same order. EPSG:32618 local XY in metres is (201.473, −258.780), (197.958, −264.686), (194.815, −269.966). Each point falls in its sole matching BIN at 1.512 m inside the outline and at least 2.756 m from another. This repeated inset may reflect record construction. Retain the labels without inferring door positions or reordering the lots. All five MN points also fall in their named current footprints, including three on 1085790. These are municipal associations, with no inference of independent survey.
* **Date boundaries.** Both revised predicates agree with strict annual membership, the eight prior holds, bank restriction, 1800 exclusion and exact snapshot across 508,184 combinations each. The 44 off-snapshot building discrepancies and 36 raw-only monument calls on those sampled dates are gone. The 21 recorded filters per district each reconcile to 313 or 799. January 1, July 15, December 25 and December 27, 2026 give 275 MN and 746 QN. December 26 alone among tested dates gives 289 and 754.
* **Reader and narrow view.** The reader with 1924 selected suppresses the gold shapes for 1090084 and 4538648 until switching the records to December 26. Counts change 205 to 289 and 270 to 754 respectively. Some aqua outlines in Queens remain nearby in 1924. They are separate candidates. The narrow captures retain July 1, 1951 after an invalid date and flag the differing 2024 image. The Queens edge leaves a conspicuous empty band below the orthophoto. A coverage-edge indicator would help. The MN reader's narrow selector clips the end of the BIN, which remains legible in the card. I found no blocking regression in the reviewed views. These checks cannot establish historical survival or 3D completeness.

Run these additional checks from the same shell using the R1X viewer sources.

```sh
node "$R/boundaries.mjs" "$S/r1x/viewer/pack" --final | diff - "$R/revised.json"
.venv/bin/python -B "$R/final.py" "$S" | diff - "$R/final.json"
```
