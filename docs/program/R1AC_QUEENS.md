# R1AC · Which side of 33 Street?

**The south sign points consistently favor 33-04 over 33-02. Across 31 Avenue the preferred footprint changes with the order.** This tests the map. Business occupancy and post survival remain unknown. Retain BIN 4008898 at southeast by street grid, its 1924 hold and the separate alternatives 4008899 next door, 4009053 and 4009006 opposite. No historical registration or entrance approved.

The [preregistered tests](../../research/r1/twentyninth/queens/design.json) extend [R1AB](R1AB_QUEENS.md). The southern order pair and city aerials were known. The new independent evidence is the DOF instrument index. The additional north-side and surface tests are new analyses of municipal sources. [Eight observations](../../research/r1/twentyninth/queens/review.csv) remain open, including the 1946–69 furnishings question and possible 1970–99 access evidence. No claim of round acceptance.

## What the street numbers establish

NYC DOF [ACRIS legals](https://data.cityofnewyork.us/d/8h5j-fqxa) and [master records](https://data.cityofnewyork.us/d/bnx9-e6tj) join by document ID. An initial numeric and letter filter omitted 17 identifiers containing underscores. The replay explicitly checks both sets and retains all [32 rows](../../research/r1/twentyninth/queens/index.csv). Dates below are recorded dates unless specified.

|Queens parcel|Earliest entry returned|First numbered record returned|Limit|
|---|---|---|---|
|623 lot 39 · 33-04|BK_6640014200456, deed June 8, 1966|FT_4620002134162, October 4, 1985|No street number on the 1966 row|
|623 lot 38 · 33-02|BK_7440077800721, deed August 13, 1974|FT_4520001947352, June 6, 1983|BK_8040125700600 also lacks an address in 1980|
|625 lot 108 · 33-01|FT_4910007477991 and FT_4030007478003, December 15, 2000|2003120102364001 and two related records, dated October 16, 2003 and recorded July 4, 2004|The series cannot establish the earliest use of the number|

All 36 legacy BK-prefixed rows in the surrounding lot 35–47 query for block 623 lack street numbers. The absence of a label on the 1966 deed is a poor reason to infer later renumbering. The lot 38 deed FT_4580002071258 dated December 26, 1984 and recorded January 17, 1985 gives 33-02. Evidence for this label predates the HPD registration examined in R1AB.

**Do not depict an access corridor.** Master FT_4970002009697 gives document type EASE, recorded April 17, 1984. The [corresponding legal record](../../research/r1/twentyninth/queens/legal_scope.csv) names 33-02 31 Avenue and sets the easement field to N. Only lot 38 appears in the borough-wide document lookup. These are distinct fields. A right of passage, party wall, beneficiary or extent cannot be recovered from them. Seek a redacted instrument plan before making any assertion. The review uses no party details.

## Reference lines and competing frontages

[DOT sign orders](https://data.cityofnewyork.us/d/qt6m-xctn) run eastward from 33 Street on the south side and westward from 34 Street on the north. For each order I measured the chord between its two geocoded signs, using provisional EPSG 2263 to 32618 and the viewer origin. Projecting the modern corner vertices onto that axis gives the range relative to the order's first building line. No translation was fitted. One offset unit is interpreted as one foot. Distances to outlines use the whole modern polygon, including returns.

|Order|Near sign offset from first building line, m|Projected corner range, m|Distance to corner / neighbor, m|Closer under 360 one-metre displacements|
|---|---:|---:|---:|---|
|South S-244487 · 1969|9.14|−0.11 to 6.40|6.20 / 5.60|33-04 every time|
|South S-847596 · 1989|9.14|−0.79 to 5.72|6.58 / 5.66|33-04 every time|
|North S-244486 · 1969|47.55|53.23 to 59.57|8.73 / 6.65|33-03 every time|
|North S-847576 · 1989|62.79|54.77 to 61.08|6.70 / 10.31|33-01 every time|
|North S-979742 · 1998|60.05|53.43 to 59.95|6.35 / 9.21|33-01 every time|

The [offset test](../../research/r1/twentyninth/queens/offsets.csv) challenges the earlier simple distance-margin warning. Moving the sign point by one metre at each integer bearing changes both distances together, preserving the south ranking despite a 0.605 m margin. This sensitivity test does not bound actual positional error. The northern chords measure 47.61, 51.16 and 48.87 m against nominal spans of 156, 167 and 160 ft. Distinct orders may concern different fixtures. The 1989 northern point projects beyond the modern corner even though that building is nearest. Reject using a nearest-footprint join to position a shop. BIN 4008927 at 33-03 Broadway fails the street test.

An [exploratory stress test](../../research/r1/twentyninth/queens/stress.csv) extended the same bearings beyond the frozen 1 m. At 3 m, 54 of 360 shifts of the 1969 south point give 33-02 the shorter distance. The 1989 south point changes at 96 of 360 directions at 5 m. Both north-side decisions persist at every tested radius. The directional counts describe sensitivity only. No probability or georeferencing precision follows.

The [fixed aerial windows](../../research/r1/twentyninth/queens/windows.csv) place the two southern points at (160.36, 100.34) and (161.70, 101.02) in the 256 px site frame measured from the northwest outer edge. Their 5 × 5 windows overlap heavily and both have median brightness 74.7 in 1996. The aerial does not resolve a sign face. No fixture survival follows from the similarity.

## Can resurfacing be dated by appearance?

I screened all 14 [OTI mosaics](../../research/r1/second/epochs/epochs.json) against [DOT actual paving dates](../../research/r1/twentyeighth/queens/paving.csv) and [separate permit windows](../../research/r1/twentyeighth/queens/works.csv). I converted zoom 18 Web Mercator pixel centers to the local UTM grid. The check of raster to footprint coordinates reproduces the R1B vertex pixels within 0.4 m per axis. This tests the conversion only. The design used DCP as shorthand for the street axes. The actual masks use the city street segments 9130, 9131, 190748 and 24511 retained in [the four scene axes](../../research/r1/thirteenth/atlas/plan.json) from 12 to 28 m away, excluding the junction itself. E and W denote 31 Avenue, N and S denote 33 Street by street grid.

The statistic is change in the strip median of mean RGB on a 0–255 scale, minus the median change across the untreated comparison arms. A directional lead requires at least 10 levels of relative darkening at all three half widths. The [36 measurements](../../research/r1/twentyninth/queens/strips.csv) retain raw levels and controls.

|Logged paving end|Target and layers|Raw change, 1.5 m|Relative change at 0.75 / 1.5 / 2.5 m|Decision|
|---|---|---:|---:|---|
|September 23, 2009|E · 2008 to 2010|+0.67|−3.33 / −1.92 / −3.17|Fails by 33-02|
|September 23, 2009|W · 2008 to 2010|−19.33|−27.00 / −21.92 / −24.17|Lead on opposite arm|
|September 6, 2013|S · 2012 to 2014|+1.67|+1.00 / +4.67 / +5.17|Fails|
|July 27, 2018|N · 2016 to 2020|+3.33|−13.00 / −13.17 / −10.00|Relative threshold met, absolute strip brighter|

The shared 2009 paving date with opposite image results is the decisive negative. In 2012–14 even the west comparison arm fell 20.83 levels. The north result depends on the controls, with the widest mask exactly at threshold. Cars, centerlines, shadows and color processing can overwhelm paving contrast. Retain DOT end dates as administrative project evidence. Reject a dark patch as a date or a brighter patch as evidence the project failed. The July 1, 2024 app clock cannot date the image relative to Q202301009 milling July 12 or completion August 9. The 2022 permits at 33-02 separately authorize work.

**Crossing detail found during review.** I enlarged original source rectangles [89,169) × [14,94) fourfold without interpolation for 2006, 2008, 2010, 2016, 2018, 2020, 2022 and 2024. Thin box outlines dominate 2006 and 2010. Repeated broad pale stripes across several approaches are clear in the 2018 layer and persist through 2024, with varying visibility. Traffic masks some of the 2016 view. [DOT Enhanced Crossings](https://data.cityofnewyork.us/d/6ax4-q5k4) returned no points within 50 m. That program is narrower than all marked crossings. No installation year, ADA judgment or construction phase assigned.

## Compact comparison and replay

I checked the actual R1AB B launcher and every Queens scene file byte-for-byte against R1AA D. They match. I reexamined [all six pinned browser captures](../../research/r1/twentyeighth/queens/views.json) from that identical build alongside the site frames, with no new browser run. The crossing and diagonal trace still sit beside the omitted southern row in 1924. The 1951 scene shows intermittent light patches across the diagonal street grid and dark corner, with no identifiable fixture. In 1996 the pale roof edge falls outside the selected strip, too far to treat the outline as a survey. In 2024 the stripes are visible in the app. The stepped neighbor replaces the gold rectangle upon selecting 33-04, while 33-01 switches across the avenue. These are contemporary hypotheses. The survey geometry cannot be backdated to a deed or sign order. The four reader mosaics share imagery ancestry with the comparison series. The intermediate years provide additional temporal checks.

[Public query receipts](../../research/r1/twentyninth/queens/receipts.json) pin URLs, timestamps and response digests. Replay reads the retained ACRIS responses, R1AB POSTQ file and screenshots, R1B epochs cache and R1AB B pack. Optional public.py fetches public facts into scratch and reuses cached responses. Use a separate scratch root for future live comparisons. No historical photographs copied into the repository.

```sh
P=research/r1/twentyninth/queens
S=/workspace/scratch
.venv/bin/python -B "$P/replay.py" "$S"
for k in index legal_scope offsets strips windows stress; do
  cmp "$P/$k.csv" "$S/r1ac-queens/$k.csv"
done
sha256sum "$S/r1ac-queens/SignOrders.png"
```

The private 1440 × 820 SignOrders.png chart is original work from NYC DOT qt6m-xctn and OTI 5zhs-2jue. SHA-256 390ade77abc8d48573a42fc0c18db6c3f673954a0a584adcc72554c72bf405d6. Its top diagram uses equal longitudinal scale with building lines aligned. It does not depict measured post heights. The contact sheets remain local. No distribution, external publication or historical approval.
