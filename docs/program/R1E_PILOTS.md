# R1E · Charlotte Street and Eastern Parkway inventory audit

The audit accounts for every pilot dossier. It does not certify a historical reconstruction, exact registration or publication rights. Keep deployment held. No imagery or composites accompany this report.

| Area | Dossiers | Primary | Separate | Missing | Modern outline eligible | Metadata only |
|---|---:|---:|---:|---:|---:|---:|
| Charlotte Street |597|183|0|414|38|376|
| Eastern Parkway |197|95|1|101|85|16|

## Why records disappeared

Use [reconciliation.csv](../../research/r1/fifth/pilots/reconciliation.csv) keyed by full UID. The 414 Bronx omissions are positions 181–594 beyond the selection cap. They have 404 lots and 403 distinct labels. Of these, 363 fall outside the comparison frame and 13 cross its edge. In Brooklyn 85 failed the rim address screen (especially Plaza Street aliases). Another 16 on lot 3011830001 at 1000 Flatbush fall south of the latitude cutoff 40.6705. The separate site 3029669 counts once. No duplicate BIN or identical polygon among the 515 omissions. Shared labels are unsafe joins.

Only select a single modern outline when served is no and action is outline_only. Never infer its dates from the aerial or nominal year. The two fallback years on 2127567 and 2126571 are suppressed. Six eligible Bronx outlines lack a clean enclosed address point. Refrain from placing entrances. The original 269 existing and 10 held include separate and curated cases. Check runtime date restrictions separately. A record can exist in the source scene while withheld on screen.

### City evidence

[Receipts](../../research/r1/fifth/pilots/receipts.json) identify public NYC Open Data queries, hashes and failures including the corrected job query. The 786 municipal polygons (5zhs-2jue) agree on geometry and MapPLUTO BBL. Eight curated cases are separate. Compare city.csv by BIN against PLUTO 64uk-42ks, address points uf93-f8nk, landmarks gpmc-yuvp and DOB ic3t-wcy2. The historic overlap flag screens intersections over 5% of current area among BIN/lot candidates. The separate overlaps.csv expands to historical polygons ipkp-snf6 in the query envelopes and logs 34 same-BIN or over 0.5 m² intersections from 97 candidates. Neither query establishes historic continuity.

* **1679 Southern Boulevard** BIN 2010525 ranks 181. AP 2019061 is 0.94 m inside. Lot 2029780198 contains the outline. Both municipal year fields give 1913. Alteration 200776286 filed in 2004 and signed off 2005-11-25 undermines direct reuse of modern details.
* **Montauk Club** BIN 3024467 at 25 8 Avenue illustrates the rim error. LPC identifies the club, 1889–91, with aliases 19–25 8th Avenue, 253–265 Lincoln Place and 15–19 Plaza Street. AP 3030420–22 support 13, 15, 17 Plaza St W. Retain the differing numbers. 96.86% of footprint falls on lot 3010600001 while PLUTO uses condo lot 3010607501. Hyde 1911 plate 24 independently names the club ([prior study](R1D_BX_BK.md)). Reject a generic tenement interpretation. No dated facade follows from this match.

## Permit and aerial challenges

See events.csv for permit and certificate groupings. A signoff dates an administrative action. A roof does not establish final occupancy.

* **1490 Boston Road** BINs 2010271 and 2010272 now share lot 2029650051. AP 9210725 gives 1490 Boston and 9209474 gives 1471 Louis Nine. The latter building's 381.126 m² footprint lies inside historic 2010271 DOITT 842444 on former lot 59. Present 2010271 overlaps three predecessors by 534.024, 188.360 and 20.311 m². Demolitions 200827551, 200921235 and 200921244 on lots 59, 49, 51 were signed off 2005-04-29. NB 200920879 has a 2004-12-08 permit entry and 2005-06-15 fully permitted date. First temporary certificate found 2012-09-12, final 2016-05-06. Dark rectangular form in 2001–02 gives way to a bright horseshoe spanning both records by 2006. Court details differ in 2008 and 2012. Withhold both in 2005. Completion remains unresolved.
* **856 Washington** 3029639 carries a 1928 field against PLUTO 2017. DM 321229782 on lot 105 signed off 2016-12-13. NB 320909059 links lots 105 and 7501, fully permitted 2017-04-13. Eight legacy temporaries from 2019-09-09 and 29 NOW renewals yielded no final. Dark flat form 2014/16, pale construction appearance 2018 and bright roof 2020 support withholding current geometry through 2019.
* **Brooklyn Museum** 3029667 historic matches are displaced. Distinguish DM at 200 Eastern Parkway lot 26 and NB 320039971 at 990 Washington lot 30. Avoid blanket reassignment.
* **1323 Southern** 2010494–97 share lot 98. June 2018 demolition signoffs and NB 220152803 on 2010494, final certificate 2026-09-16, challenge the four nominal 1931 records. Rows in 2016, exposed frames in 2018 and joined pale form in 2020/22 warrant review. At 1370 Lyman, 2010367 overlaps a 2003 predecessor by 92.33%. Dark 2001–02/06 and light 2012/24 roof tones alone cannot resolve identity. 2010477 overlaps a 2010 predecessor by 99.79%. Keep these offscreen.

## Private replay

From repo root, use the project Python environment. Supply an authorized private cache and a fresh private output directory outside the checkout. Cache files retain receipt IDs. There is no network step. The raw replay requires the exact previously captured bytes.

```sh
P=research/r1/fifth/pilots
python "$P/reconcile.py"
python "$P/reconcile.py" --raw "$CACHE"
python "$P/transitions.py" "$CACHE" --private-sheets "$PRIVATE_OUT"
python "$P/check_scene.py" "$PACK"
```

[aerials.json](../../research/r1/fifth/pilots/aerials.json) records 56 XYZ tile URLs, SHA-256, catalog links, source credits and diagnostic hashes. Zoom 18 Web Mercator, rounded global pixel at WGS84 footprint centroid, 184 px square sampled to 285 px. No fitted transform or blind control. The 2001 token is **2001–02**. NYC Orthos catalog gives “NYP DOS” verbatim for that layer, New York State Orthoimagery Program 2006–18, no source credit on 2020, NYC OTI 2022/24. Treat all as private inspection under NYC terms. No redistribution clearance, including epoch.png and annot.png.

## Render review

Independent pack replay found all 123 closed outlines and no extra held entries. Maximum Hausdorff separation below 0.000068 m measures serialization only. Visually reviewed 34 final pilot plan/inventory views across 1440 and 390 px and six additional withheld views. Fixed widths 700/160 m Bronx and 700/180/85 m Brooklyn keep focal targets visible. 1679 sits near the coverage edge. Its bright 2024 roof, washed 1924 image and deep 1951 shadow prevent exact cadastral comparison. Montauk’s curved roof reads best in 2024. Earlier shadow obscures northern returns. Wide 1924 views show eastern Bronx and southern Brooklyn joins. Ritter and Flatbush negative controls show no selected line. Both Boston selections show 2005 records distinct from 1996 imagery. Washington is withheld in 1996. Mobile evidence can require scrolling.

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
|---|---|---|---|---|---|---|---|
| PE1 | Inventory | Silent exclusions | UID partition | Source | Coverage | R1E | 794 accounted, 515 outside original set |
| PE2 | Geometry | Edge leakage | Modern opt-in only | Viewer | Comparison | R1E | 123 closed outlines, 392 metadata only |
| PE3 | Dating | Reused identities | Withhold contested shapes | Evidence | Timeline | R1E | 3 IDs × 2 widths withheld in sampled years |
| PE4 | Registration | Roof displacement | Seek independent ground controls | History | Held | R1E | 0 historic approvals |
