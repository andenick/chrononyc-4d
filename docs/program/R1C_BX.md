# Charlotte Street • R1C archival challenge

Seven partial results and two unresolved checks cover all remaining Bronx P1 and P2 rows at `7d5025f`. **No historical acceptance or release.** See the [decisions](../../research/r1/third/bx/decisions.json) and [receipts](../../research/r1/third/bx/receipts.json). The original queue and earlier findings remain unchanged.

## Error and decision log

| Check | Cameras | Prior risk | Test | Result | Remaining error | Decision | Next evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-BX04-01 | 07 | Plan treated as completion | Compare bids, 1924 roof and footprint | Three rear projections broadly correspond | Entrance and acceptance undated | Hold exact form | Board minute and signed elevation |
| F-BX06-01 | 06 | Center poles assumed installed | Check historic route and Boston curve | Parallel bands in 1924 | No surveyed centers or brackets | Class C only | Track plan with two road ties |
| F-BX06-02 | 06 | Car, bus and removal assigned one date | Review ERA holdings and 1951 imagery | Index gap at 1948 and saturated pavement | No final service or removal date | Unresolved | Timetables and pavement contract |
| F-BX08-01 | 03, 04 | Catalog shell mistaken for image | Read RG 412 JSONL item | May 1973 regional caption recovered | No street and both media requests denied | Reject parcel attribution | Permitted view and two landmarks |
| F-BX10-01 | 03, 12 | Visit photo substituted for local accounts | Check newspaper catalogs | No verified issue page | Portals unavailable and IA coverage incomplete | Unresolved | Authorized October 1977 run |
| F-BX12-01 | 08 | A single prototype assigned to every home | Compare drawing, invoice and BIN | Typical lot 33 differs from invoice lot 31 | Signed grade and section missing | Keep variants apart | Installed plans |
| F-BX14-01 | 02, 08 | Count of 80 taken as phase identity | Join agreement and footprint IDs | Five agreement blocks versus nine proposed | No dated lot-change map | Withhold phase | Signed subdivision sheet |
| F-BX15-01 | 05, 09 | Filing counts mistaken for distinct openings | Group jobs and compare roofs | Seven legacy numbers, two stucco leads | Facades obscured from overhead | No bay changes | Street elevations |
| F-BX16-01 | 11 | Counts treated as individual trees | Intersect four series with land and street masks | Repeated coordinates and inactive records | No dated planting or lamp plan | Generic canopy only | Yard and lighting schedules |

## Parcel and asset implications

**Charlotte Gardens.** The [HUD report](https://www.huduser.gov/portal/sites/default/files/publications/pdf/HUD%20-%203954.pdf) contains several distinct exhibits. Printed p. 24 shows an illustrative street layout and p. 25 marks a typical lot 33, 1505 Boston Road. The present address point 2017722 matches BIN 2009863, BBL 2029390033, DOITT 495250 dated 1985. A small rectangular roof appears in 1996 and 2024. Its current footprint envelope of 52.95 × 26.32 ft includes the full polygon extent. Avoid scaling the nominal 48 × 24 ft house to this box. Printed p. 29 invoice 14505 dated December 6, 1983 instead cites lot 31 and a four-foot extension at the living room end. The cost detail distinguishes a 44-foot base and extension. The basement photo and competing descriptions cannot establish visible foundation height at either lot.

The September 1983 summary on pp. 30–31 describes ten initial homes and 80 more over nine additional blocks. Agreement FT_2590000626359, recorded October 16, 1985, contains 7 lots on 2939, 8 on 2965, 32 on 2966, 13 on 2967 and 20 on 2977. Its lone lot numbered 31 is on 2965. Lot 33 on 2939 is absent. After correcting the borough and block padding in two failed queries, all 80 distinct ten-digit BBLs join to tax lots. The footprint join gives 50 single-row lots, 29 doubles and one triple. Five footprint years are absent. Both records on 2029770307 say 1996. No inferred installation dates or occupied-home counts follow.

**School, corridor and side walls.** Record and Guide volume 106 OCR lines 462389–94 and 471064–69 identify bidding for Bronx PS 61. The superintendent's 1920–22 report lines 2893–98 cites an unnamed Bronx school. The matching dollar amount elsewhere in volume 106 belongs to Manhattan statistics. The current school envelope measures 191.96 × 121.19 ft. The long roof, outer returns and rear middle projection appear in 1924. Road bands south of it follow Boston Road around the bend. The [ERA index list](https://erausa.org/periodicals/headlights-indexes/1940s/) skips 1948. Neither the surrounding indexes nor 1951 image brightness can date conversion. Preserve the [earlier route limits](R1_TRANSIT.md).

At 1500 Boston, jobs 220485311 and 240277623 identify side stucco in 2015 and elevation repairs in 2020. NOW filings X01144816-I1 and P1 share a root number. Neither the 1996 inner roof recess nor deep street shadow in 2024 can show a storefront alteration. For school job 201024097, signed off August 25, 2010, the scope includes asphalt, sidewalk and replacing 70 feet of retaining wall with cast concrete and a fence. The field markings in 2024 differ from the plainer 1996 yard.

## Tree replay

Use the original rectangle from −73.895 to −73.891 and 40.8335 to 40.838. Test point coverage in order by school lot 2029390045, garden, sidewalk, roadbed, remaining tax lots and remainder. Current sidewalk and roadbed polygons serve as approximate street limits. The four series gave zero school matches. Many older observations share coordinates. No absence of real school trees follows.

| Series | Records | Sidewalk | Roadbed | Other lots | Remainder | Distinct street points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1995 | 85 | 0 | 65 | 20 | 0 | 29 |
| 2005 | 103 | 0 | 103 | 0 | 0 | 48 |
| 2015 | 247 | 191 | 50 | 0 | 6 | 241 |
| Forestry | 586 | 244 | 52 | 275 | 15 | 279 |

The 1995 street subset includes six planting spaces. The 2015 street subset includes four stumps. The Forestry street subset includes 36 retired records and six stumps. A separate search around Model T Community Garden X342-GT001, south of the original window, returned 28 covered points including 25 Full, two Retired and one Shaft. Keep this comparison separate from the school.

## Readback and rights

[NARA's public export](https://www.archives.gov/developer/national-archives-catalog-dataset) resolved the duplicate web shell. A bounded search of the RG 412 manifest sampled six full shards and 330 short range responses before finding [shard 335](https://nara-national-archives-catalog.s3.us-east-2.amazonaws.com/descriptions/record-groups/rg_412/rg_412-335.jsonl), line 22. Verify the complete shard digest and select `record.naId == 548330` if pagination changes. The item, credited to Chester Higgins in May 1973, identifies a South Bronx tenement incinerator, local ID 412-DA-5843 and agency number 098/23/005843. The catalog lists unrestricted access and use. The GIF and TIFF returned 403. No image was inspected or linked to a residence, event or cause.

The ledger has 181 digested bodies and 56 unavailable or size-limited attempts. It includes the full NARA match and omits transient range probes. Four private 384 px square inspections per vintage used verified z18 NYC Office of Technology and Innovation tiles (CC BY 4.0) at three footprint centroids and a nearby comparison point. Compare unmarked and projected current outlines without fitting. Calculate envelopes in EPSG:2263 using minimum rotated rectangles. Imagery dates are mosaic labels. No independent registration or public export is claimed. Only factual observations are retained from HUD figures and railroad indexes. Newspaper review, reproduction and community approval remain held.
