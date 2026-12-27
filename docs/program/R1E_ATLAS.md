# R1E · Union Square and Astoria inventory reconciliation

**No unaccounted IDs.** The original catalog has 1,307 spatial parts. The R1D private review at `69ebea1` served 1,112 of those parts, including records hidden by time filters. A count of 313 or 799 refers to this narrow comparison set. The new single-record context view is separate. Neither number measures historical completeness.

## Accounting

| Area | Snapshot rows | Geometry rows | Spatial parts | Main review | Context exclusions |
|---|---:|---:|---:|---:|---:|
| Union Square | 842 | 462 | 467 | 313 | 154 |
| Astoria, 33 St at 31 Ave | 1,463 | 840 | 840 | 799 | 41 |

All 22 original payload hashes matched. The offline assembly reproduced the two expansion documents. [Source rows](../../research/r1/fifth/atlas/sources.csv) give row order, digest, identifiers, role and targets. Four Manhattan centerline records and one Parks record split into two pieces each. Of the 1,003 auxiliary records, 956 matched current footprints by a unique PLUTO lot or LPC building key, 18 lacked an in-window footprint match, six had nonunique keys and 23 were designation metadata only. Attribute matches do not create geometry or certify an address for every structure on a lot.

[The inventory](../../research/r1/fifth/atlas/inventory.csv) records every part. Coordinates are local EPSG:32618 metres relative to the [origins](../../research/r1/fifth/atlas/summary.json). The locator is the supplied point, line midpoint by length or a polygon interior point. Use the original geometry for drawing. The bounds and hash refer to the full part, before clipping. Prior and current describe the original atlas and R1D review windows. No served IDs repeat. All served properties and coordinates match after conversion to point or polygon arrays, addition of the prior window class and one explicit label change for 4430932. Its 30-98 33 St alias remains unresolved.

- **Manhattan** admits 280 current and 24 former polygons and nine modern monument points. The comparison builder excludes 78 street lines, 60 unresolved railroad-structure polygons, two park parts, two Open Street approvals and 12 station entrances. Twelve of the 154 context parts cross the expanded frame. Keep the 12 entrance records outside the context viewer pending terms and identity review. These are separate counts.
- **Queens** admits 754 current and 45 former polygons. It excludes 39 street axes and two program segments. Fifteen of the 41 cross the expanded frame. No park, rail, entrance or monument part was returned in these snapshots. A query returning zero cannot prove historical absence.
- `scripts/r1_review.py::survey` selects by class. The 195 exclusions do not reflect evidence quality or a failed spatial join. The context total after holding entrances is 183. A clipped edge must not become a claimed terminus.

## Duplicate and chronology tests

[Pair records](../../research/r1/fifth/atlas/duplicates.csv) preserve 248 distinct ID pairs with a shared key, multipart parent, equal geometry or footprint intersection over 0.01 m². Categories overlap. The threshold removes numerical slivers from this diagnostic only. Never merge on BIN or BBL alone. The two exact geometry pairs are both in Manhattan.

1. Former DOITT 446850, BIN 1009385, covers the same 173.35 m² twice. Only the row ending in 2016 has an interior year interval. Keep the absent end date unresolved.
2. Irving Place records 132 and 133 both cover East 16th to East 17th with school approval dates 2024-09-05 through 2025-06-27. Preserve both IDs and count one spatial corridor.

[The temporal test](../../research/r1/fifth/atlas/overlap.csv) applies the original strict year rules before R1E changes. Among 87 current/former intersecting pairs, 13 could appear together. Seven have intersection-over-union below 0.00053. Two smaller overlaps with former BIN 4519118 are 2.22 and 7.36 m². Neither proves a building replacement. Four exceed 0.50 and merit separate adjudication.

| Place | Years jointly admitted | Overlap ratio | New municipal evidence and decision |
|---|---|---:|---|
| 30-22 32 Street, 4008493 | 1911–2002 | 0.544 | DOB demolition 401520902 signed off 2003-06-30. New building 401596144 signed off 2004-06-14 at the same address, block 615 lot 45. Hold the modern footprint through 2004. The earlier shape remains a hypothesis. |
| 30-86 36 Street, 4009963 | 2011–12 | 0.687 | House and garage demolitions 420164119 and 420164128 signed off May 17 and 18, 2010. Job 420092278 has a final certificate on 2012-09-26. Hold both overlapping variants for the two disputed years. |
| East 14 Street, 1085790 | 2000–03 | 0.665 | New building 101880243 signed off 2004-02-02 at 140 East 14 Street, lot 27. Current footprint maps to lot 22 with 126 East 14 Street. Hold both during overlap pending a lot history. |
| 30-59 and 30-61 31 Street, 4008475 and 4008474 | 2000–07 | 0.500498 | New building 400612690 signed off 2001-11-20 at lot 14. Demolition 421018035 signed off 2015-06-04 at lot 13. Two retired rows for 4008474 have different end years. Avoid a merge or a choice of wall based on the date alone. |

At 30-89 31 Street, 4008520, block 615 lot 83, demolition 401469709 was signed off 2003-02-10 and new building 401481883 on 2006-01-30. The 2003 construction attribute cannot date completion. Job 421242989 concerns a **garage** at 30-85 31 Street. Do not remove a main building on that basis. Across both areas 32 former parts have no usable strict interior year. Sixty-nine Queens buildings have a 1924 year and cannot be placed at an unknown flight date on that evidence.

## Door and storefront evidence

[Receipts](../../research/r1/fifth/atlas/receipts.json) retain exact field-limited queries, dates and hashes. MN, QN and CONFLICT are DOB legacy job applications. WORK and PERCON are permit issuances. LPCA is the LPC permit table. CofO and COCON are certificates. The [action index](../../research/r1/fifth/atlas/actions.csv) traces the 18 cited jobs and approvals to 89 field matches in hashed snapshots. Row numbers start at one and only apply to these response hashes. Repeated selected rows are counted once for corroboration. A missing sign-off or certificate in these pulls is not a finding of noncompletion.

- At 33-01 31 Avenue, DOB 421302156 describes 17 French doors and two entry doors in existing openings. The EW/OT permit numbered 3138353 was issued 2016-03-25. At 31-05 33 Street, DOB 420963577 describes a new exterior door. Permit 2134012 was issued 2014-04-30. Neither job has a sign-off in the selected rows. The program and addresses cannot place a particular opening on either frontage.
- Union Square Savings Bank, 101 East 15 Street. DOB 104582033 concerns entrance repairs, permit 316518 issued 2007-07-03 and job signed off 2008-01-18. On the same lot LPC-08-1157, PMW-08-1780, issued 2007-08-10 for replacing or modifying a door. These are consistent scopes without a common drawing identifier. Job 102240219 for a temporary East 15 Street ramp was disapproved. Do not model that ramp.
- At 31 Union Square West, LPC-25-02548 issued 2025-02-28 includes automatic-door actuators. DOB NOW M01100366-S2 refers a ramp to a separate application. Neither supplies a historical entrance location, bay or occupied date.

## Decision register

| ID | Domain | Gap | Specification | Rail | ADR / track | Wave | Quantitative pass gate |
|---|---|---|---|---|---|---|---|
| AT1 | Inventory | Different totals | Check 22 payloads and 1,307 parts | Evidence | Survey | R1E | 0 unmatched served IDs |
| AT2 | Context | Missing classes | Keep one record distinct from epoch views | Rights | Access | R1E | 12 entrances withheld, 183 candidates |
| AT3 | Timeline | Simultaneous geometry | Escalate high overlaps | Truth | Chronology | R1E | 4 high-overlap cases, 0 automatic merges |
| AT4 | Entry | Permits lack pose | Require surveyed or dated visual ties | Truth | Facade | R1E | 0 openings authorized |
| AT5 | Surface | Program shift | Keep administrative lines distinct | Truth | Road | R1E | 0 barrier positions verified |

Run from [the ledger folder](../../research/r1/fifth/atlas/) using Shapely 2.1+ and pyproj. Point REVIEW to the private R1D review folder and CACHE to the expansion response packets. The lightweight verification requires only Python and the repository.

```sh
python -B reconcile.py "$REVIEW" --cache "$CACHE"
python -B sources.py "$CACHE"
python verify.py
```

Verification first failed on the missing inventory and passed after assembly. All evidence remains in private review. No sign-off, distribution or change to original files.

## R1E private build challenge

The packaged scene retains all 1,112 primary IDs. It exposes 142 Manhattan and 41 Queens context records one at a time. Twelve Manhattan entrance IDs remain outside both sets. Independent cuts of the original lines and polygon boundaries at the review box reproduced all 183 clipped paths to within 0.000066 m Hausdorff distance. Source and name agree for each. This tolerance tests coordinate serialization and clipping only. It says nothing about the accuracy of the underlying survey.

**Screen placement.** I inspected the initial desktop and mobile captures, compared hashes with the final set and reinspected the 16 changed images. The other 12 were identical. [Final frame measurements](../../research/r1/fifth/atlas/frames.csv) cover 16 fixed plans at two scales, two years, two areas and two widths, plus 12 single-record renders at three years, two areas and two widths. All 28 WebP and screenshot hashes match the capture manifest. I projected the declared plan directly, and independently calculated the modern-record camera from the original clipped bounds. No image fit or historical correction was applied.

In the central 80% of width and 28–76% of height, sampled every third column and second row, grayscale correlation against the packaged source reached 0.99902–0.99999 for plans and 0.93386–0.99265 for overlays. Horizontal reflection of the expected samples yielded at most 0.296. Projecting the original park and program lines into the full frame placed every rasterized line sample within three device pixels of the orange stroke in all 12 examples. This is a positive stroke-location check. It cannot by itself detect additional marks or establish historical alignment.

- **Union Square**. The 600 m comparison includes the long pale 1924 scan gap cutting the northern park. Paths radiate about a conspicuous circular center. The 1951 image has a more strongly branching network of light paths, with deep southern shadow. The 170 m views show how poorly that shadow constrains the edge. The revised preset identifies the southernmost vertex on part 2. The inventory selector isolates the main part, `enfh-gkve-M089-0`. In 2024 the broad plaza and planted area fall within the modern management outline. No monument, planting date, grade or previous park boundary follows from that fit.
- **Astoria**. At 560 m the 1924 open patches contrast with the closely spaced roofs of 1951. The 120 m views show the intersection and shadows but cannot fix an entrance. The modern `uiay-nctu-214-0` record follows just the first span of the 33rd–35th Street program. The 2024 approval dates remain explicit. Corresponding endpoints differ from city segment 9130 by about 0.92 m in plan. The displacement describes a translation and cannot establish a curb setback. The line rides near the apparent southern road edge in parts of the older imagery. Original area road errors of 12.748 m (1924) and 6.317 m (1951) exceed that offset. Keep actual closures, barriers and access unplaced.
- **Usability**. At 390 px the sticky year buttons and the modern-record caption remain visible even where the scrolled panel partly conceals its prior heading or warning. The long program selector truncates the source ID. Scroll to read the complete card before identifying a record. Desktop and mobile frames retain the source year separately from the inventory filter.

**Timeline challenge.** I ran the ordinary-view eligibility function extracted from the viewer TypeScript against the private scene. Independent expected intervals covered the four high-overlap pairs and the additional 4008520 hold. Annual probes at December 26 from 1600 through 2026 cover 474,824 record-years and 37,149 pair-years. The holds remove 125 previously eligible record-years. Seven pairs remain jointly admitted for at least one year (two Manhattan, five Queens), all below 0.018 intersection over union. None of the four major overlaps survives joint admission. Continue to investigate small shared edges and changes of lot.

All 104 dated browser observations agree with the predicate. I checked all 18 corresponding timeline screenshot hashes and visually inspected the images at 390 and 1440 px. Both disputed East 14th Street outlines are withheld in the cited 2000 and 2003 examples over 1996 imagery. The two different Queens jobs at lots 13 and 14 remain distinct. One of two retired 4008474 records still represents lot 13 outside the contested pair. At 4008493 in 1951 the modern shape is withheld while the retired hypothesis can be highlighted. Its roof edge remains ambiguous. The revised message distinguishes the 2003 demolition from 2004 new-building sign-off. The 4009963 and 4008520 cases show the appropriate intervals. The bank and Astoria doorway notes agree with the municipal record scopes. None warrants a door mesh or precise placement.

For a private replay use NumPy, OpenCV, the viewer's installed TypeScript and the dependencies above. Supply the R1E review folder and the directories containing `captures.json` and `timing.json`. MUNICIPAL is the separate private directory of query responses keyed by receipt ID. The checks leave accepted status false.

```sh
python -B trace.py "$MUNICIPAL"
python -B display.py "$R1E_REVIEW" "$VIEWS" /tmp/atlas-frames.csv
cmp frames.csv /tmp/atlas-frames.csv
node timeline.mjs "$R1E_REVIEW" "$AFTER"
```
