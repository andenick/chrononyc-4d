# R1N · Four changing roof sites in Manhattan and Queens

**Retain separate histories.** A Manhattan BIN occurs on two different outlines. A second corner changes BIN while retaining an underlying tax lot. In Queens a certificate naming 31-34 33 Street identifies a different BIN from the current address point. Two flights show nearly level median upper surfaces there. Neither the address nor the apparent roof continuity establishes a single building.

This is a private diagnostic, with no historical registration, occupancy determination or round acceptance. The [design](../../research/r1/fourteenth/atlas/design.json) distinguishes physical observations, approvals, initial permits, fully permitted dates, sign-offs and certificates. All calendar dates below are administrative unless a flight or mosaic is specified. Compare with [normalized events and lot intersections](../../research/r1/fourteenth/atlas/chronology.json).

## What changed and when

**124 East 14 Street · BIN 1084306.** The entire 952.97 m² former polygon (OTI 708336) overlaps the current 1,225.38 m² shape (1294221), to two decimals. Both use 1005590016. The former carries 1993–2019 and 24 ft. The current carries 2021 and 286 ft. PLUTO gives 2020, 22 floors, alterations in 2019 and 2020. Active HPD 12008 still records two legal stories at 114 East 14 under 1084306. This collision defeats a simple lookup by either BIN or lot.

- Demolition jobs 100581595 and 100581602 received permits on February 5, 1993. Both show March 18, 2002 sign-offs. Their sign-off dates alone cannot describe the condition in 1996.
- New building 100708799 at 114 East 14, block 559 lot 16, proposed two stories and 25 ft. Initial permit 569163 issued May 13, 1994. Fully permitted December 2, 1994. Its BIN 1009072 now identifies the neighboring building on lot 12 at 106 East 14. The 1993 field does not safely date a completed roof during 1994. Retain a conflict flag outside the 1996–2026 sample. The permit does not uniquely identify 708336.
- Demolition 123654296 received permit 3534854 on May 2, 2019 and sign-off August 8. New building 121189203 proposed 22 stories and 286 ft. Permit 3674293 issued August 12, fully permitted August 14. The [DOB NOW](https://data.cityofnewyork.us/d/pkdm-hqz6) query returns 22 records for this job, including initial certificate 1084306-0000001, application CO-000010046, issued November 8, 2021. No completion date is inferred from the renewals.
- The June 15 sample can retain the former shape through 2018, suppress both 2019–21 and display the current proxy from 2022. This does not establish absence of construction or rule out a low structure early in 2019.

**8 Union Square South · BIN 1087833.** The current address points are 5196348 for 8 Union Square, 5147785 for 128 University Place, and 5147784 for 36 East 14. OTI gives base lot 1005710021 and MapPLUTO condominium lot 1005717505. Former 1009398 (488170) and current 1087833 (1105206) intersect by 348.46 m². Respectively 94.67% and 94.98% of the outlines lie within today's mapped base lot 21.

Demolition 104190750 at 36 East 14 received permit 1661666 August 11, 2005 and sign-off December 30. New building 104059787 at 128 University Place received permit 1858762 November 18, 2005, fully permitted March 23, 2006, signed off December 16, 2011. Both jobs use 1087833. The proposed 15 stories and 196 ft differ from the OTI 186 ft roof field. HPD 885738 reports 15 legal stories. Former construction year zero is unknown, with a 2005 demolition field. Do not infer an empty site from a missing historical polygon. Preserve the current strict through-2006 exclusion. The first ordinary proxy in 2007 lies in a gap between the two image observations. The later sign-off does not show that no roof existed in 2007.

**33 Street · block 614.** The same 2010 clearance-looking surface and 2012 pale structure appear in two offset crops. Their world pixel origins differ by 31 columns and 52 rows. These are overlapping observations of the same flights. They do not independently confirm two completed buildings.

| Lot | Earlier demolition BIN | Job and initial permit | Sign-off | Later record |
|---|---|---|---|---|
| 54 | 4008446 at 31-30 | 420050919 · 2164184 | 2010-01-15 | 4538214, footprint 1258075, PLUTO 31-30 and 5 floors |
| 57 | 4008447 at 31-34 | 420050900 · 2164212 | 2010-01-14 | 4542385, footprint 1250452, PLUTO 31-34 and 6 floors |
| 60 | 4008448 at 31-40 | 420051339 · 2164246 | 2010-01-15 | Partially overlapped by 1250452 |

All three demolition permits issued September 22, 2009. Earlier demolition approvals 410199404, 410199413 and 410200223 under 4538214 lack fully permitted and sign-off dates in this query. The separate 2009 permits carry stronger evidence of progression. The bounded historical footprint query returned no Queens records here. The 2008 imagery contradicts any resulting vacancy interpretation.

New building 420029392, proposed six stories and 54 ft, identifies **4538214, lot 54, 31-34**. Initial permit 2355666 issued January 26, 2011 and fully permitted April 4. Six temporary certificates start July 23, 2012. Final and job sign-off September 20, 2013. [DCP Housing Database](https://data.cityofnewyork.us/d/br6q-ssj3) 26Q2.1 reports July 23, 2012 as completion, matching the first temporary certificate. It derives its location from the BIN building footprint. Treat this as a dependent source. Active HPD 942113 agrees with the 31-34 number and six stories on lot 54. No direct 4542385 new-building or certificate record was found in the corresponding bounded queries.

I compared coordinates after projection to UTM 18N. The housing record point lies inside 4538214 and 7.81 m outside 4542385. Current NYC address point 10173410 for 31-34 lies inside 4542385 and **14.68 m outside 4538214**. These are distances to the polygons. Neither point establishes doorway placement. The [DOF tax-lot polygons](https://data.cityofnewyork.us/d/i38t-6if2) cover 96.21% of 4538214 with lot 54 and 3.79% with 57. Of 4542385, 489.63 m² (75.41%) intersects 57, 159.10 m² (24.50%) intersects 60, and 0.60 m² intersects 61. These are current overlays and cannot certify earlier lot bounds. The R1M scene polygons have only a point in common, at local (−85.1683, −78.8122) m. Keep the 2012 current-shape exclusion for both. A 2013 proxy does not imply final occupancy. Do not transfer the certificate between BINs.

## Independent flight challenge

After reading the filings and inspecting the mosaics, I recorded [height tests](../../research/r1/fourteenth/atlas/elevation_design.json) before sampling. [108 pinned NOAA EPT packets](../../research/r1/fourteenth/atlas/nodes.json), 69 new and 39 reused, supplied two acquisitions. Codes 4920 and 9306 share distribution, reference systems and processing. As in [R1M](R1M_ATLAS.md), the EPSG:6347 airborne coordinates minus the EPSG:32618 scene origin approximate local metres. Absolute elevations are NAVD88 metres, EPSG:5703. This is an unadjusted comparison with no surveyed tie. No metadata or surface fitting was applied.

Exclude withheld points. Use classes 1 and 6 first returns at least 2 m inside, and a median class 2 ground level within 8 m outside the modern polygon. At 1084306 restrict upper points to the inset overlap with the former footprint. [Detailed outputs](../../research/r1/fourteenth/atlas/elevation.json) include distributions and days derived from adjusted GPS seconds. The Manhattan samples cover March 27, 2014 and May 4 and 17, 2017. Queens covers April 6, 2014 and May 4 and 11, 2017.

| BIN | Samples 2014 / 2017 | Ground 2014 / 2017 | Absolute upper median | Height above local ground |
|---|---:|---:|---:|---:|
| 1084306 | 1,461 / 10,954 | 12.58 / 12.63 | 20.07 / 20.14 | 7.49 / 7.51 |
| 1087833 | 365 / 3,126 | 11.86 / 11.93 | 66.43 / 65.905 | 54.57 / 53.975 |
| 4542385 | 1,050 / 8,169 | 13.49 / 13.48 | 30.01 / 29.99 | 16.52 / 16.51 |
| 4538214 | 351 / 2,778 | 12.895 / 12.86 | 29.98 / 29.96 | 17.085 / 17.10 |

The East 14 low-surface test (<15 m) and University Place high-surface test (>35 m) both hold in each flight. The earlier East 14 mass at 7.32 m is plausible for those dates. The modern 87.17 m mass is incompatible there. The Queens absolute medians differ by just 0.03 m in each flight, far below the prespecified 0.5 m separation. The 1.22 m difference between 54 and 58 ft inventory heights cannot justify a roof step. Different local grades affect relative heights. Similar surface levels cannot establish a shared structure.

## Visual register

I inspected all 56 original 256 px crops at native scale in chronological sheets. The [OTI layer and crop pins](../../research/r1/fourteenth/change/sources.json) preserve source attribution. NYC OTI via maps.nyc.data, CC BY 4.0, cropped to the review windows. Each label refers to a mosaic. The 2001 entry is a 2001–02 composite. Exact exposure, wall placement and completion dates remain unresolved.

| Reference | 124 East 14 | University Place | 33 Street south · 4542385 | 33 Street north · 4538214 |
|---|---|---|---|---|
| 1924 | Multiple tones along street | Dark divided corner | Path and dark edge | Small repeated shapes |
| 1951 | Divisions obscured | Bright corner, weak detail | Varied shapes | Bright rectangular patch |
| 1996 | Pale low roof with green behind | Angular surfaces, dark center | Separate dark strip | Light rectangle |
| 2001–02 | Similar outline, east shadow | Broad dark strip | Narrow dark roof | Bright adjacent form |
| 2006 | Shadow covers much of site | Disturbed surface and linear edges | Dark rectangle and front strip | Textured lighter rectangle |
| 2008 | Pale rectangular roof | Narrow roof along street | Dark rectangle remains | Prior pale group remains |
| 2010 | Rear green strip persists | Narrow roof with dark edge | Broad brown surface | Brown surface overlaps |
| 2012 | Similar lower assembly | Bright streetward edge | Extended pale surface | Connected-looking pale band |
| 2014 | East portion shaded | Elongated roof | White cover with dark details | Angular bright end |
| 2016 | Rear trees more evident | Similar roof strip | Repeated central details | Angular end persists |
| 2018 | Low cover remains | Deep edge shadow | White strip | Bright end and trees |
| 2020 | Disrupted, textured surface | Elongated roof, dark surrounding blocks | Variable white cover | Similar angular end |
| 2022 | Distinct striped assembly | Narrow edge and dark band | Pale strip persists | Similar northern end |
| 2024 | Stripes persist in shade | Similar narrow edge | Paired light and dark details | Similar end with nearby shadows |

## Decision register

| ID | Risk | Primary check | Competing explanation | Viewer treatment | Residual | Next test | State |
|---|---|---|---|---|---|---|---|
| N01 | Same BIN | 2014/17 low returns | Identifier carried forward | Distinct shapes | 1994 date | Original plans | Held |
| N02 | 2020 year | 2021 initial certificate | Year field differs by agency | Keep gap | Exact transition | Dated progress photos | Held |
| N03 | Missing early corner | 488170 and 2005 permit | Unknown start | Explain omission | Earlier extent | Prior plan | Held |
| N04 | 2007 mass | 2006 and 2008 views | Work in progress | Proxy only | Completion | 2007 observation | Held |
| N05 | Same address | Point-to-polygon distances | Retrospective numbering | Keep BIN 4538214 certificate | Lot history | Filed site plan | Held |
| N06 | Overlap | 4542385 on 57 and 60 | Different source boundaries | Flag mismatch | Legal division | Dated cadastral map | Held |
| N07 | Roof step | 0.03 m median difference | Grade and equipment | No inferred step | Local variations | Cross-section | Held |
| N08 | Vacancies | 2008 roof detail | Historical data gaps | No vacancy declaration | Prior footprints | Surveyed records | Held |

## Replay

The first offline check failed because the chronology did not yet exist. The [completed replay](../../research/r1/fourteenth/atlas/check.py) validates municipal digests, event joins, geometry, height results and crop hashes. From the checkout with the original private caches, run `python research/r1/fourteenth/atlas/check.py /workspace/scratch` with Shapely 2.1+, pyproj, NumPy, laspy and lazrs. No browser or network is needed for the check.

The [retrieval log](../../research/r1/fourteenth/atlas/receipts.json) includes encoded public queries and hashes. Inputs include DOB jobs ic3t-wcy2, permit issuance ipu4-2q9a, certificates bs8b-p36w and pkdm-hqz6, OTI footprints 5zhs-2jue and ipkp-snf6, addresses uf93-f8nk, HPD kj4p-ruqc, PLUTO 64uk-42ks, DCP housing br6q-ssj3 and tax lots i38t-6if2. Initial JOB and FP field errors were corrected by JOB2 and FP2. The initial CONEW identifier returned 404 and the official catalog identified pkdm-hqz6. The complete address directory ZIP was outside the size budget. The query-based address check does not purport to enumerate every alias. Data are private review inputs. No imagery, personal details, deployments or uploads in the package.

## Built comparison · B

I compared desktop captures from A (`be308f10`) and B (`a8343679262fe64e474030e37f1678e12822ae7aaea8a3d5606c8a46aaeb2550`). At 124 East 14, A's 2018 view exposes only a small orange wedge amid taller neighbors. The revised angle reveals a much longer roof edge. As a visibility diagnostic I counted pixels with red above 180, red minus green above 85 and red minus blue above 110 over columns 0–1084, rows 75–979 of the 1440 × 1024 JPEGs. This count grows from 6,605 to 12,893 for the former mass and from 50,922 to 57,863 for the 2024 mass. This measures projected screen coverage, including any similarly colored pixels. A foreground block still hides part of the lower mass. The earlier date opens over a separately labeled 2024 aerial, so the base underneath is not evidence of 2018 ground conditions.

The default Manhattan pairs preserve the low-roof comparison at 2018 versus 2020 and the disturbed-corner comparison at 2006 versus 2008. The latter's 3D view shows the elongated modern proxy visibly at the corner. The 1994 conflict and the provisional 2007 proxy now appear in the filing notes. The two 2010/2012 Queens defaults keep the pale roof visible, the current locator dashed and 3D entry disabled at the 2012 date. The lot 54 note correctly distinguishes the street number on the certificate from the PLUTO address. The lot 57 note explicitly prevents transfer.

I inspected four B comparison sheets, four default desktop captures and five 3D views. Across the 64 sheet cells (14 chronological views plus the second year of the 2001–02 composite and the 2012 trace for each site), the source and plan captures match A byte for byte. The 128 eligibility checks also match A by record ID (1994 and 1996–2026 per site). The two years assigned to the composite share one observation. At 1084306 the former proxy still appears in disputed 1994, both masses are withheld in 2019–21 and the current one begins in 2022. “Absent” describes a missing eligible model. Older roof detail and the 2012 Queens pair show why readers cannot infer cleared lots from that label.

The 2024 Queens views select the longer notched southern mass for 4542385 (DOITT 1250452) and the shorter northern mass for 4538214 (1258075). The continuous pale surface across both in 2012 supports the shared timing challenge. Its texture cannot establish the precise property line, a roof step or party-wall construction. No new identity swap or chronology regression found. These remain provisional visual checks.
