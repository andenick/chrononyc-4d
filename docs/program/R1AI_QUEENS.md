# R1AI · Astoria · Which avenue, which side, which hours?

**Keep 33-02 withheld in 1924.** A printed reference to opening Jamaica Avenue in 1849 gives no limit at Rapelje. The strongest new evidence at the actual crossing concerns scheduled curb use between 1969 and 1998. None of these findings resolves a building start, curb geometry, entrance, rail alignment or surface appearance.

[Design](../../research/r1/thirtyfifth/queens/design.json) froze the questions and R1AH screenshots against 585a90d7. The [14 observations](../../research/r1/thirtyfifth/queens/review.csv) add a first reference to 13 of 67 previously empty questions. Twelve observations cover the district or comparison sites. Only the paired sign records locate the two sides of the target block. All remain open. [Trace](../../research/r1/thirtyfifth/queens/trace.csv) gives the precise page or order for each. [Legacy](../../research/r1/thirtyfifth/queens/legacy.csv) adds 34 citations to 28 distinct prior notes with no previous trace. Where a conclusion depends on both legal and master rows, or two printed sources, retain both locators.

## Street, school and utility checks

J. S. Kelsey’s [1896 history of Long Island City, p71](https://archive.org/download/historyoflongisl00kels/page/n86_w1090.jpg), Library of Congress copy, reports that in 1849 Halsey and partners subdivided farms and opened Broadway, the Crescent, Emerald, Academy and Grand streets and First, Second and Jamaica avenues. It gives no Fourth or Fifth Avenue return. The adjoining picture is labeled **Third Ward School**. The text beside it reports a 100 by 200 ft donation on Academy for the **Fourth Ward School**. The [1882 Munsell history, p285](https://archive.org/download/historyofqueensc00unse/page/n309_w1100.jpg), Columbia copy, separately describes Newtown No. 3, eight donated lots and legislation on 16 March 1850. Eight equal lots on a 20,000 square foot site would average 2,500 square feet. Neither an identity nor a lot shape follows from arithmetic. A ward number is also unsafe across consolidation.

[Kelsey p88](https://archive.org/download/historyoflongisl00kels/page/n103_w1090.jpg) reports earlier services in the village courthouse on Broadway, a German Second Reformed church on **Second** between Grand and Jamaica dedicated 23 June 1867 and enlargement in 1889. [Munsell p292](https://archive.org/download/historyofqueensc00unse/page/n316_w1100.jpg) gives the same dedication, four lots, a bilingual school from November 1868 and a neighboring parsonage in 1871. Similar wording and chronology could reflect one parish source. No classroom plan, lot side, setback or doorway is recovered. The [street photograph on the following Kelsey page](https://archive.org/download/historyoflongisl00kels/page/n104_w1090.jpg) belongs to **Mount Carmel at Newtown and Crescent**, by caption and text below. Its gable, fence, trees and oblique dark road line cannot be used as the German church, a rail identification or a street view at 33-02. Exposure date remains unknown.

Kelsey pp23, 74 and 78–79 separate 1853 gas organization, a ferry charter in 1864, a Manhattan terminal change from 86th to 92nd Street in 1868 and a later street railway approach via Vernon and Boulevard. The 1851 NOAA chart already names an Astoria Ferry. The charter cannot date first service. The station image below the street railway paragraph is captioned Long Island Railroad Station. Munsell p283 reports Belgian block in a First Ward improvement district and water mains only for intended districts. Neither text authorizes a track, paving type, gas main or actual connection here.

## Contemporary records and local challenge

| Order pair | North from 34 toward 33 | South from 33 toward 34 | Recorded window |
|---|---|---|---|
| 2 April 1969 | S-244486 Mon/Thu | S-244487 Tue/Fri | 8–11 am |
| 31 October 1989 | S-847576 Mon/Thu | S-847596 Tue/Fri | 8–11 am |
| 27 October 1998 | S-979742 Mon/Thu | S-979716 Tue/Fri | 8:30–10 am |

The [12 NYC DOT rows](../../research/r1/thirtyfifth/queens/curbs.csv) have sign coordinates. Property, curb and building references are excluded. Compare the sign descriptions and sides first. The two southern coordinate pairs in 1989 recur exactly in 1998 despite the changed wording. Repeated coordinates supply no second survey. The hours are restrictions associated with completion orders, subject to later sign-code revisions. They do not establish that a sweeper arrived, who parked, or continuous enforcement. The 1996 aerial falls between records. Do not interpolate a restriction from cars visible in one exposure.

Internet Archive requests ia0, ia1 and ia4 returned zero catalog hits for the assessment combinations. The street query ia3 gave 33 modern webcam titles. No recordings were fetched. Seven Columbia searches returned zero. The remaining query, Armac and Long Island City (cu4), returned only the already known 25 October 1913 p784. **Map 696, LP 1257, adjoining assessments and a deed fixing both returns at 150 ft remain missing.** No presumption of absence. The 1895 and 1896 Lathrop and Rapelje descriptions are different streets from Briell. Two printed 97.7 legs and CP417's later 195.24 ft nominal width do not supply that missing side. Preserve the indistinct long leg and both east and west hypotheses from [R1AH](R1AH_QUEENS.md).

## Independent application inspection

I inspected the five pinned Astoria areas frames and the reserved routes-b orbit. The 1924 record filter suppresses the orange selection. The same photograph with the July 2026 outline puts the long orange rectangle across the pale strip, with a weak diagonal line toward the dark interior. In 1951 a dark patch and glare along the adjoining row defeat separation. In 1996 multiple roofs are legible but individual shadows, curb hours and signs remain unresolved. In 2024 the painted crossing clarifies the axes without supplying earlier geometry. The low-detail orbit labels December 2026 records over the 1924 mosaic and shows the paving page beside the roofs. This combination is a comparison only. The paving row has no evidence for the roof series. On the 2458 × 3798 scan of p19 a checked native crop x262 y586 width1863 height56 includes both ditto marks and the amount. Keep the header and preceding Sheet Asph. row available for interpretation.

## Replay and scope

Run from the repository in the original private workspace.

```sh
.venv/bin/python -B research/r1/thirtyfifth/queens/replay.py /workspace/scratch
```

The script reads the immutable R1AH evidence, checks report and frame hashes and 78 [receipts](../../research/r1/thirtyfifth/queens/receipts.json), checks catalog outcomes and paired curb rows, verifies exact historical note keys and compares four generated CSVs. Visual readings remain manual. The optional public.py accepts a **new** empty cache directory for this pass's bounded online searches and scans. The Internet Archive scan index differed from printed pagination, so use the visually checked print pages and exact URL digests. Pre-1931 US publications are US public-domain evidence. NOAA charts are historical only. NYC municipal data are used as facts under NYC Open Data terms. No scans, personal records, geometry changes, approvals or public distribution.
