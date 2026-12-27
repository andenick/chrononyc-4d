# Union Square • 19 former outlines outside default review

**Keep all 19 available for comparison only.** The six addresses at East 19th and Park Avenue South have the strongest replacement evidence. A single successor BIN carries six separate demolition records. In contrast, the almost perfect fit at 38 East 19th is consistent with a database merger. A viewer should show these as distinct kinds of evidence.

## Sample, source semantics and checks

The R1X exception list was known. I fixed the tests in `research/r1/twentyfifth/manhattan/design.json` before testing the records. Fresh OTI and DOB queries and new intermediate image cuts are exploratory. This is a retrospective challenge with no blind score. All conditions stay open.

- Select Union Square historic UIDs with blank review in R1X revised.csv. Nine lack usable starts (eight zero, one absent), eight lack ends, one has the 1800 hold and one has both outlines suppressed in its only interior years, 2000–03. Do not substitute archive edit time for a missing end.
- NYC OTI *Building Historic* dictionary dated 2025-10-09 (receipt metadata) includes demolition **and significant alteration**. Construction before 2002 is generally accurate to a decade at best. Zero means unavailable. Demolition year is a year, with no day supplied. Alteration year is unpublished. Last edit records archive addition and older statuses can be inconsistent. BIN is nonunique, 1000000 unassigned, DOITT 0 legacy and OBJECTID local to this dataset.
- Recover source rows by their sorted JSON hashes, then match fresh records by DOITT, BIN and both raw years. Base lot is available even where the old sample had no MapPLUTO lot. Compare scene polygon unions in local UTM metres. In cases.csv the best positive intersection-over-union is independent of identifier. Joint cover divides intersection with the union of all current footprints by former area. Neither score identifies a successor. Roof lean, boundaries, partial plots and related digitization limit inference.
- jobs.csv retains distinct filing combinations. Match initial permits by job and same work type. Same dates in two string formats count once. The lot_DM field uses Manhattan base lot on queried jobs, not a complete reverse lot index. Compare signoff separately from first issuance, fully permitted status and certificates. A blank can reflect query scope. Records can carry the successor BIN retroactively. OTI also uses DOB and imagery, so agreement is dependent.

## Case register and visual challenges

Numbers in bold are DOITT IDs in cases.csv. The source-only panels show 1924, 1951, 1996, 2024, then the former polygon over 2024. A separate set shows OTI 2001_2 (treat as 2001–02), 2006, 2008 and 2010. No pixel adjustment, registration claim, occupancy inference or vacancy finding follows.

**644645, 490589, 550514, 150287, 684271, 220686** · Block 848 lots 33–38 in order. BINs 1016170–75 have missing starts and 2006 ends, added September 2007. Under **1087725** the six DM jobs match 49 and 51 East 19th, then 234, 236, 238 and 240 Park Avenue South. See per-lot job numbers and April–May 2006 permits. All six signoffs are July 24, also the first NB 104251382 permit date. That NB cites lot 38, while current 1107635 cites base 33 and billing 7505. Its 2007 construction field and January 2010 job signoff describe different milestones. Combined IoU 0.819, with only 56–60% cover over the two East 19th lots. A white streak crosses 1924 and shadow overwhelms 1951. Distinct strips in 1996 and 2001–02 give way to disturbed brown strips in 2006 and a light rounded corner mass in 2008 and 2010. This supports redevelopment, without dating individual roofs or first construction.

**323931** · 57 Irving Place. 1924 has a broad white gap, 1951 is washed out. Irregular darker roofs in 1996, 2001–02 and 2006 contrast with a dark cut and pale construction surfaces in 2008 and light roof work in 2010. On successor 1088551 DM 104935974 issued December 2007 and signed May 19, 2008, the NB 104915193 initial issue date. Inventory says 2010, final certificate July 2014. Preserve all four events.

**488170** · 36 East 14th. A narrow strip along the road differs between 1996 and 2024, despite IoU 0.9445. DM 104190750 and NB 104059787 (128 University Place) use 1087833, lot 21. NB permit November 2005 precedes December DM signoff. Inventory says 2006 and NB signoff 2011. High agreement can survive replacement.

**143745** · 16 East 16th. Archive says Alteration with no end. DM 123923102 describes six stories and 70 ft, issued September 2021, signed May 2023. NB 121206408 spans old 1016077 and new 1091051, nine stories and 104 ft proposed. The latter has a September 2022 permit and December 20, 2024 initial CO record (nowCO). Irregular 1996 roof and cluttered 2024 surface do not isolate completion. Strong replacement challenge even with IoU 0.8954.

**446850** · OBJECTID 32646 lacks an end. Its exact geometry twin 43122 has end 2016 and a different UID. Constructed and Demolition records entered six minutes apart in June 2019. Under successor 1090822, lot 22 has November 2015 permits at 116 University Place, 32 and 34 East 13th, all signed March 2, 2016. NB 121193378 got a November 2019 final CO with divergent BIN fields (1090822 and 1088402). Small corner shapes and heavy shadows preclude choosing among three addresses. Preserve both records without copying the end.

**0** · 140 East 14th. Former 1999–2004, current 1999, both 1085790 lot 22. NB 101880243 cites lot 27, permitted 1999, fully permitted 2001 and signed February 2004. Dark rectangular feature near vehicles in 1996, then a brown interior within a bright perimeter across 2001–02 through 2010. No clear wholesale clearance in 2004. Later CO renewals 104257322 do not resolve the old outline.

**222613** · 53.85 square metres on park lot 2. Unassigned BIN, no current overlap. Early frames indistinct, canopy by 1996 and in the 2001–02 and 2006 frames, 2008 work area and stall-like shapes, paving visible in 2010 and 2024. Job 110042588 carries a withdrawal flag and refers to 20 Union Square West, BIN 1016108. No evidence ties this polygon to that pavilion or verifies 1800.

**1284577 and 145073** · Block 819 lot 39. The 19 square metre shape with end 2021 remains indistinct. Both entered October 2025. Current BINs 1084649 and 1015420 share 149.65 ft but years 2026 and 1900. Disapproved NB 104285444 concerns lot 32. A1 121208870 at 122 Fifth, ten to eleven stories, fully permitted March 2022 and initial CO May 2023, cannot date the small patch. Group IoU 0.8443.

**263189** · 842 Broadway DM 101011076 signed 1995 precedes the 1996 start, so it cannot supply an end. 1996 looks like a broad smooth pale field compared with broken roofs in 1924 and a multi-part courtyard in 2024. NB 101247312 at 140 Fourth Avenue first issued August 1996, fully permitted 2000. Current 1009217 and 1087083 together fit the former at IoU 0.9973. Test subdivision before assuming replacement.

**305676 and 33161** · 225 and 233 Park Avenue South, paired Alteration edits March 2023. Elongated court and adjacent darker rectangle remain legible in 1996 and 2024. Combined IoU 0.9982. A1 renewals on both BINs and M00725671-I1 on hold do not establish a physical boundary change date.

**472178 and 693442** · 38 East 19th, paired Merged edits February 2024. Combined IoU above 0.9999 against 1080755. White streak in 1924, compartments still apparent in 2024. CO renewals 123502192 on the remaining BIN cannot establish continuous fabric since 1900.

## Independent pre-DOB source

I compared the printed 1912 G.W. Bromley & Co. *Atlas of the Borough of Manhattan*, Pocket and Desk Edition, New York, Columbia University Libraries copy on Internet Archive, identifier `atlasofboroughof00gwbr_3`. The title is n4. I inspected four fresh leaves and revisited n119. These are US public-domain published plates, used privately for factual comparison. No raster is embedded. The following are native pixel regions (left, top, width, height), not transformed or treated as survey controls.

- n119 plate 100 (1095, 200, 1240, 1220). East edge of block 848 shows the 49/51 East 19th frontage followed by four stacked east-facing strips, consistent with the later filing geography. The small numerals are weaker than the count and orientation. This makes the lot sequence plausible as early as 1912, without establishing that any structure lasted through 2006. American Lithograph and Belvedere labels in nearby 847 offer a check on wrongly carrying current lot boundaries backward.
- n118 plate 99 (0, 945, 1070, 1020). Block 874 shows American Woolen Co. at lot 1 and Pocono Bldg at 4 with a power station farther east. The different names and parcels support testing two historical records despite the near-perfect combined fit. Do not date a current plan from printed names.
- n120 plate 101 (1290, 1150, 770, 640). Block 819 shows lot 39 and nearby 7 West 17th. Adjacency alone does not move the disapproved application onto lot 39.
- n102 plate 83 (1110, 360, 700, 1180). East 14th numbers 36 and 34 at the lot 21 frontage in 571. Narrow divisions on 570 make today's lot 22 a poor retrospective key. n101 plate 82 west of Fifth was rejected for this eastern frontage.

## Replay and restrictions

Use the two scripts in the study directory with the pinned private caches. R1X pack is the input. NYC OTI imagery and NYC Open Data records (OTI, DOB) remain subject to city terms. The exact selected fields and URL parameters, archive page URLs and response hashes are in receipts.json. No names of applicants or household searches. Site labels describe records only. No new rights, community approval, release or asset change.

```sh
P=research/r1/twentyfifth/manhattan
X=/workspace/scratch/r1y-manhattan
W=/workspace/scratch/r1x/viewer/pack
python "$P/audit.py" "$X" "$W" /workspace/scratch/expansion/sample/union_square-ipkp-snf6.json /workspace/scratch/r1m-atlas
python "$P/panels.py" "$W" "$X" 3 | display -
```

Pass 0, 1 or 2 instead of 3 to see all 19 cases in order, seven per sheet except the last. The extra tile panel uses local XY through EPSG:32618 to Web Mercator z18. Keep its 156-pixel neighborhoods separate from parcel tests. Panel position alone cannot distinguish heights, roof overhangs or ground access. Repeating the source queries later can return changed data. Keep any changed payload as a separate version. The scripts require matching inputs and do not fetch anything.

Next obtain dated elevation or survey plans for the 848 two-lot setback and compare a before/after pair on 843 between the 2021 permit and 2024 initial CO. Resolve 446850 against a contemporaneous lot map before assigning any one DM job. Require a source identifying the specific park object before using its 2008 field.

Replay passed all pinned byte checks, the 19-case UID, BIN and endpoint checks, exact regeneration of cases.csv and jobs.csv in memory, the twin geometry equality check and the six distinct block 848 demolition sets. All eight program cross-references load as open. No current or former interval changes are recommended from these checks alone.

## Independent final-frame review

I inspected the actual browser JPEGs in the R1Y viewer capture directory for build index SHA-256 `0593ca9d1cc23fec5dae39be46705b1d133fdbc79daa6c88c8ea3ffcc7429f43`. I compared all 19 clean and 19 gold views, 18 available teal views and the three mobile widths and failure frame against the separate source panels. The 56 desktop comparison frames show 224 aerial panels. R1X supplied the independent scene shapes. Record numbers below follow browser order and cases.csv.

**Render checks.** For every recorded UID, status, archive edit day, base lot and listed DM numbers agree with cases.csv. The missing, disputed and unverified years display as expected. For all 18 pairs, top-match coverage and IoU reproduce within half a tenth of a percentage point. Top match uses one polygon. For example #08 shows 79.2% while all current shapes cover 99.88%. At #17 the corresponding figures are 49.7% and 56.11%. These are different questions. Reading the first as all replacement ground would undercount.

I sampled each boundary at 0.30 m intervals and projected to each captured square from the held polygon's bounds midpoint and side length max(60 m, 1.5 times its longest bounding dimension). I excluded points within one pixel of the panel edge or outside. All remaining samples across the 148 traced panels have the expected color within three screenshot pixels. For reproduction use rounded origin and panel width from report.json, positive Y up, Euclidean distance to gold pixels (R > 155, R−B > 65, G−B > 28) or teal (G > 148, G−R > 55, B−R > 42). These broad thresholds check visible strokes and placement only. They cannot detect every extra stroke or validate historical registration.

**Visible limits and discrepancies.**

- #01 disputed 1085790 has the 1996 dark surface and 2024 brown interior in the expected location. #02 tiny patch and #04 larger shape remain distinct despite the shared lot. #03 has a lower-edge 1924 gap clear of most evidence. The city status and same-lot DM warning belong together here, with no proven date of disappearance.
- #05, #06, #15, #16, #17 and #18 correctly revisit the same 848 corner with six distinct strips and one larger successor. #05 and #16 are especially weak in 1924. The predefined masks cover 73.4% and 83.2% of their old outlines. The source streak is visibly narrower than the hatched band. Treat hatching as a caution region, not a measurement of lost pixels. The 1951 shadow obscures these sites even where there is no hatch. #10 has an actual broad white gap, with 67.0% of its old polygon inside the 1924 mask. Clean mode intentionally omits hatching.
- #07 places the unassigned footprint over trees or paving depending on year. The disabled comparison and warning against inferring vacancy are justified. #08 exposes the 1996 pale surface and the difference between a single modern component and the former block-wide shape. Its 1995 DM job predates the displayed start. Same-lot language is accurate, but the screen omits the filing date and could invite misreading this as a later removal.
- #09 and #11 show complementary parts of the long roof and court. #12 correctly lists three jobs without assigning one to the small corner. #14 nearly repeats the former outline in teal despite the documented DM and NB. #13 and #19 have separate gold strips and the same teal merger, with a 1924 streak across both and a narrower 1951 mask over part of #13.
- **Three teal comparisons extend beyond the fixed window.** Intersecting the full comparison with the displayed square leaves about 0.34% of #01, 0.27% of #17 and 6.58% of #19 outside. The #19 lower edge is the clearest visible cut. The figures concern the entire comparison polygon. A future “comparison continues outside frame” label would preserve fixed scale while disclosing this. All former outlines fit.
- At widths 320 and 390 the first four aerials fit above the fold with additional text below. At 768 the lower pair needs scrolling. The captured failure leaves all four images blank with a retry prompt. I reviewed supplied frames only and did not exercise scrolling or network recovery.

These checks support using the sheet to investigate competing interpretations. They leave every date and identity hold in place.
