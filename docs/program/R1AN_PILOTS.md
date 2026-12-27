# R1AN · The Arch skyline and the school corner

**The Arch needs two different visual checks.** The front loses tonal separation against grass. In the alternate view, nearby windows compete with the sculpture's outline. The 1895 front and east views show what the sculptor intended before bronze casting. Neither view can date the installation or set the height of the crown. In the Bronx, a five-story project at the right intersection fails the school identity test.

[Reserved checks](../../research/r1/fortieth/pilots/design.json) · [Nine open observations](../../research/r1/fortieth/pilots/review.csv) · [Classification](../../research/r1/fortieth/pilots/scope.csv) · [Fourteen page links](../../research/r1/fortieth/pilots/trace.csv) · [Receipts and contrast samples](../../research/r1/fortieth/pilots/receipts.json)

## Brooklyn · construction sequence

The Brooklyn commissioner’s [1895 report, p12](https://archive.org/download/annualreportofde1895broo/page/12_w630.jpg) gives four different states of work in one passage.

* Crews had removed, reshaped and increased the number of granite posts to extend around the Arch with a granite curb. Walk paving was in progress. The bronze chain was still prospective. The pictured lamp and posts lack scale.
* MacMonnies’ group had reached the stage preceding casting. Rotate the [front plate](https://archive.org/download/annualreportofde1895broo/page/13_w630.jpg) a quarter turn counterclockwise. Four horse heads flank a central shield under an elevated wreath. Outer winged figures extend beyond the bodies. The caption says the group is **to be placed**. The [east view on p15](https://archive.org/download/annualreportofde1895broo/page/15_w630.jpg) shows the horse profiles projecting beyond the flanking figure. Both use a dark background. No Arch masonry, date of exposure, pavement contact or cast shadow fixes the group in the plaza.
* Side groups were in preparation. The separate Lincoln and Grant interior reliefs had been placed, with official acceptance pending. No doorway dimensions follow.
* Page 15 reports evening illumination of the fountain and Arch in the remaining summer. The color offer concerns the fountain. The [1896 account, p35](https://archive.org/download/annualreportofde1896broo/page/35_w630.jpg) records subsequent difficulty keeping lights burning. Neither fixes the lamp color in a particular exposure. The central photograph on p35 is Warren.

A useful grade control lies **east of the Plaza**. The 1895 report bounds the work by Eastern Parkway, Flatbush, Washington and the patent line on p15. [Page 16](https://archive.org/download/annualreportofde1895broo/page/16_w630.jpg) describes clay and large boulders, graded sidewalks, stone flagging and work on stairs toward the reservoir tower. This supports physical work beyond the authority recorded in [R1AI](R1AI_PILOTS.md). It supplies no elevation beneath the Arch. The [December 1896 ledger, p69](https://archive.org/download/annualreportofde1896broo/page/69_w630.jpg) lists $525 and $25 for Arch repairs under December 22, then $231.08 and $166.33 for Brooklyn Heights Railroad paving on Park Plaza under December 29. Those $397.41 of paving charges cannot set a rail centerline or service date. The photo below is Ridgewood Park.

## Bronx · an apartment competes with an apparent school match

| Record and Guide | Corner and scope | Disposition |
|---|---|---|
| [January 14, 1922 p56](https://archive.org/download/realestaterecord109newy/page/56_w630.jpg) | Southeast, five stories, 127 × 92 ft, brick and limestone, $180,000 | Plans in progress for an apartment |
| [January 21, p93](https://archive.org/download/realestaterecord109newy/page/93_w630.jpg) | Southwest, six stories, printed 127.6 × 97.4, brick, $280,000 | Filing 95 under Bronx apartments |
| [July 1, p14](https://archive.org/download/realestaterecord110newy/page/14_w630.jpg) | Southwest, $135,000 first mortgage, six-story apartment on a 104 × 127 plot | Two nearby notices describe similar financing. Count once. |

The Brand name, architect surname, intersection and Wilkins office recur in January. The side and storey count change. A revision, reporting error or distinct project could explain that conflict. The July notice supports the southwest account but gives a plot size. Do not convert the earlier building figures into a survey. The [October 14 lien list, p511](https://archive.org/download/realestaterecord110newy/page/511_w630.jpg) has a further southwest call under October 6. A claim by a terra cotta company cannot specify the school's cladding.

The present NYC records i38t-6if2 and 64uk-42ks return 24 lots each on block 2939. Lot 45 is 1550 Crotona Park East, five floors, 1921, with alteration year 2005. The [existing municipal join](../../research/r1/fifth/pilots/city.csv) links that lot to school BIN 2009865. The five-storey count in January is a particularly misleading match. All three apartment descriptions fail the use test. No completion inspection, reliable entrance plan or dated school wing section was found. The Board of Education catalog query produced seven leads including school library records. The 1920–22 City Record title query returned Boston and Cañon City results. Two 1920 school bid references repeat [R1S](R1S_PILOTS.md). Volumes 107, 111 and 112 of the trade series returned 503. Search coverage remains incomplete.

## Built comparison and challenge

I visually compared R1AM's twelve focused PNGs, the three clipped 74° controls and enlargements of the four Arch crowns. The scene clock is 2026 and the OTI background is 1996. The prior cuts exclude part of each silhouette. The focused school retains dark, tall bands on both wings. The high center cannot demonstrate the [lower southern roof](R1I_HEIGHT.md) or the grade at its door. The opposing views of 2010282 have very similar black bays, a different backdrop and a dark base. No visible surface supplies the 1985–86 transition or an independent grade. The separate holds remain necessary.

The six saved date comparisons independently show the models hidden and visible at 1901 → 1902, 1920 → 1921 and 1985 → 1986. The 1924 mosaic persists in each pair. In particular, a strong arch-shaped dark mark persists in the 1901 scene without the modeled Arch. The mark belongs to the later mosaic. Treat it as a possible source of confusion, never an observation of a shadow in 1901. The 1985 view shows another similar house at left while the central subject is withheld.

For each column, I took the uppermost exact-red isolated pixel, keeping only columns starting in the upper 10% of the silhouette. I compared ordinary RGB at three pixels above and below that edge, requiring the lower sample to remain inside the isolated object. The median absolute difference uses Rec.709 coefficients on 8-bit display values. A narrower 4% band challenges inclusion of the plinth and outer posts.

| Page width | First, 10% | Alternate, 10% | First, 4% | Alternate, 4% |
|---|---:|---:|---:|---:|
| 390 | 19.51 | 38.70 | 21.72 | 33.45 |
| 1034 | 9.26 | 64.24 | 6.29 | 30.81 |

The ordering persists at two and four pixels. At desktop 53 of 55 upper-band front comparisons fall below 15 code levels, versus 7 of 29 alternate comparisons. That threshold describes the sample only. My [earlier visual concern](R1AM_SUBJECT_REVIEW.md) about the alternate remains valid for clutter. The front presents the larger measured tonal problem. Different camera distances and background textures affect the result. The blocks in the model do not resolve the wreath and flanking figures. Test a clear skyline alongside this busy control before altering materials. No exposure calibration, view matching, time transfer or historical acceptance follows.

Run `python -B research/r1/fortieth/pilots/check.py` against the stated private caches. The replay checks seven unmodified US public-domain JPEGs (1,968,584 bytes), five supplementary sources and twenty-five capture digests. Three supplementary scans, including both later 1922 notices, stay outside the book. NYC Open Data rows are factual checks. No imagery enters source control. No public deployment, outreach, transfer or approval.
