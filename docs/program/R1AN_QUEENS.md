# R1AN · Which Fourth Avenue crossing?

**Keep 33-02 withheld in the 1924 view.** The apparent band loses the current footprint center with about 1.19 m of westward motion. The held crossing error in a separate median displacement test is about 6.50 m across the street. The historical directories add two nearby locations, but no reverse frontage at Jamaica Avenue. No adjustment, new business sign, corner assignment or historical acceptance follows.

[Reserved tests](../../research/r1/fortieth/queens/design.json) · [Three open notes](../../research/r1/fortieth/queens/review.csv) · [Scope](../../research/r1/fortieth/queens/scope.csv) · [Six exact page links](../../research/r1/fortieth/queens/trace.csv)

## A near address and a corner address

In Trow’s 1898 Queens directory [the abbreviation key](https://archive.org/download/trowsbusinessres00unse/page/n16_w470.jpg) defines lowercase **n** as near, uppercase **N** as North and **c** as corner. It expands Bway and Washn separately. In the vegetable gardeners list on [business p51](https://archive.org/download/trowsbusinessres00unse/page/n66_w640.jpg) the entry reads “4th av n Bway” in Long Island City. The listing establishes neither the north side nor a parcel at the junction. The [p54 grocery column](https://archive.org/download/trowsbusinessres00unse/page/n69_w640.jpg) instead says “4th av c Washn av” in the same locality. Do not attach a grocery to Fourth and Jamaica.

A second Trow volume [business p112](https://archive.org/download/trowsbusinessres00unse_0/page/n256_w640.jpg) repeats Fourth at Washington in a different trade. Immediately above is 15th at Fifth Avenue in College Point. The adjoining entry cannot locate Fifth/Briell here. **The item metadata says 1898, but its title page at n6 reads 1904, volume VI, with 1904 copyright.** I use 1904 for this edition. The actual 1898 title is volume I, a different item. Page-number URLs alone returned City and Borough Register pages 29, 51 and 54 in the first book and a residential p112 in the other. The retained leaf URLs overcome both collisions. The first estimate n257 was a blank reverse. The next business page's Jamaica at Spruce is in Richmond Hill.

The [R1AM 1908 directory](R1AM_QUEENS.md) lists Fourth at Jamaica. The 1898 abbreviation key supports that reading as a comparison within one publishing series. It supplies no independent renumbering date. The [1908 notices](R1AH_QUEENS.md) and later CP417 remain necessary to follow Fourth/Rapelje versus Fifth/Briell. An OCR near-match in a 1903 transit list joined 14 Jamaica Avenue to Fifth at 23rd across distinct addresses. Searches in eight digitized directory volumes including 1922 and 1924 yielded no verified reverse listing with both target streets. OCR misses, line breaks and other place names prevent any inference of vacancy. No authenticated pre/post door pair or assessment map 696 emerged. The Albany finding-aid request returned 503. Four State Archives search terms returned challenge pages. No original deed or Land Papers V 130 drawing was inspected.

## Independent arithmetic on the saved views

I inspected five R1AM plan frames, the orbit and the enlarged shelf views 0 and 2. At matched 1924 the study selection is withheld. At 1924 with 2026 records, the selected outline crosses a pale strip. Deep shadow obscures the corner in 1951. The 1996 and 2024 views show neighboring roof divisions, with street markings clearest in 2024. The orbit mixes dates. In the 1920 paving table the third entry under completed contracts reads Fourth, Broadway to Jamaica, Ward 1, $22,149.95 with ditto marks above. The band card's right edge clips parts of the explanation at the saved zoom. Its points still distinguish the selected center and its neighbor. A two-metre shift changes the center test while retaining substantial overlap.

[Results](../../research/r1/fortieth/queens/test.csv) use local metres perpendicular to 33 Street, positive toward 34 Street. I rebuilt polygons from the actual viewer scene and CSCL 24511. I used the first five [manual stations](../../research/r1/thirtieth/queens/marks.csv), 20–40 m toward Broadway. Each cell gives square metres of intersection and whether the **whole footprint centroid** lies inside the strip.

| BIN and position | 2 m west | Unshifted | 2 m east |
|---|---:|---:|---:|
| 4008898 · 33-02 | 41.854 outside | 78.604 inside | 112.896 inside |
| 4008899 · 33-04 | 0 outside | 0 outside | 1.734 outside |
| 4008438 · opposite side | 0 outside | 0 outside | 0 outside |

All nine areas and nine center classifications reproduce the previous results. At the actual centroid stations, subtracting the 15 m east margin from each centroid gives signed thresholds of −1.193 m and +4.255 m. These are numerical consequences of the drawn edges. The real margins are much less certain.

As a further challenge, I excluded QN00 at the corner and QN10 at Broadway from the [1924 crossing offsets](../../research/r1/thirtysecond/queens/checks.csv). The five other offset components toward 34 Street have a median of +6.259 m. Subtracting it leaves +6.503 m at the corner and +1.002 m at Broadway. Shifting the drawn band west by that median misses both polygons entirely. Reversing the sign includes both centers. This estimator is a separate calculation using familiar marks. It supplies no independent surveyed registration. The median is comparable to the approximate 6 m uncertainty at QN00, and the two historical readings disagree spatially. Seek dated curb returns and independent stable ground marks on both sides before moving anything.

## Replay and rights

[Receipts](../../research/r1/fortieth/queens/receipts.json) pin the retrieved items, failures, scene and eight frames. The five untouched JPEGs total 1,868,844 bytes. Trow Directory, Printing & Bookbinding Co., New York, 1898 and 1904, Allen County Public Library Genealogy Center via Internet Archive. US public-domain printed editions for private comparison. No additional imagery in the repository. The date conflict must accompany any reuse of the 1904 item.

From the repository root with Shapely, using the restored private R1AM build, run

```
r=/dev/shm/chrononyc-r1an
python -B research/r1/fortieth/queens/replay.py \
  "$r/apps/viewer/review/astoria_33_31/scene.json" /workspace/scratch/an-queens \
  "$r/Evidence/QA" /dev/shm/an-queens
```

The last two paths optionally check QA and raw downloads respectively. The numerical replay verifies byte identity and agreement with the former cases. Text interpretation and visual review remain manual.
