# Astoria · what can identify the crossing?

**Keep 33-02 withheld on the 1924 selection.** The newer sources separate two adjacent buildings and resolve an ambiguous house number. They provide no surveyed 1924 curb, entrance center or proof of work at the corner. Nine new open observations have 19 citations. Another 22 existing observations have 32 citations to preserved measurements and a prior municipal extract. No question closes. These are private review findings.

## Station challenge

I fixed the target, parallel-street challenge, opposite lot and immediate neighbor in [design](../../research/r1/thirtyseventh/queens/design.json) before comparing the sources. The [1908 notices](R1AH_QUEENS.md) and [CP417](R1AG_QUEENS.md) favor Fourth/Rapelje at 33 Street and Fifth/Briell at 34 Street. CP417 was drawn in 1938 and effective September 1947. Its block dimensions cannot assign dates to individual houses or prove where the 1924 pavement ran.

I inspected the printed *Record and Guide* pages, treating two scans of the same publication as one account. See [exact pages and digest locators](../../research/r1/thirtyseventh/queens/trace.csv). US publications of 1894–1914 are past their US copyright terms. Only observations and pointers are retained here.

* On 29 September and 6 October 1894, pp459 and 495 respectively, the mortgage columns give east-side Briell descriptions **475** and **250 ft south of Broadway**, 75 × 100 and 25 × 100. On 1 May 1897 p771 another 25 × 100 description falls between those stations at **375 south**. Fourth Ward in Long Island City before consolidation neither names Fourth Avenue nor supplies a later Queens ward tie. These are district comparisons.
* On [30 May 1914 p982](https://archive.org/download/realestaterecord93newy/page/982_w1200.jpg), the Queens paragraph specifies completed **plans** for a four-story brick tenement, 50 × 86 ft, **west** side of Briell **267 north of Washington Avenue**. The [1913 proposal](R1AH_QUEENS.md) gave 150 north of **Jamaica** and ambiguous “north side” wording. A matching story count and street do not connect them. Neither record proves construction.
* On 34 Street the nominal west and east frontages each sum to 150 ft before lots 625/79 and 626/11 respectively, per [the earlier traverse](../../research/r1/thirtyfourth/queens/section.csv). Their respective 30-84 and 30-85 address points project 67.331 and 63.443 grid metres north from the avenue axis. Deducting 40 ft for half the mapped avenue leaves **180.9 and 168.1 ft** approximately. These are address points inside a block. A test using them as boundary markers fails. At 33-02 one would additionally change street and direction.

## Independent modern records

The nine NYC DOF final rolls FY2010/11–2018/19 agree internally across all six selected lots. Repeated assessments can carry existing entries forward. The address point and legal-index checks measure consistency across systems, without assuming independent surveys. Counts include blank-number groups in the denominator. These are grouped index rows, not unique transfers.

| Queens block/lot | BIN | Assessment address | Stories | Legal rows with numbers / total |
|---|---|---|---:|---:|
| 623/38 | 4008898 | 33-02 31 Ave | 3 | 4/9 |
| 623/39 | 4008899 | 33-04 31 Ave | 3 | 3/4 |
| 625/108 | 4009053 | 33-01 31 Ave | 2 | 13/19 |
| 626/7 | 4009059 | 30-95 34 St | 5 | 10/30 |
| 625/79 | 4009050 | 30-84 34 St | 5 | 33/43 |
| 626/11 | 4009062 | 30-85 34 St | 3 | 17/34 |

NYC AddressPoint assigns 31-05 and 31-07 on 33 Street to the south corner BIN and 30-95 on 33 Street to the north one. At 625/108 all numbered legal rows give the avenue form 33-01 or 3301. The street-side address survives in AddressPoint. Both 33 and 34 Street admit **30-95** on their odd side north of 31 Avenue. IDs 11755 and 11761 lie 28.834 and 26.701 m along their respective street axes. Even station similarity would allow a false match. Require street, borough and building identity. Do not use a business application as a door survey.

The first spatial filter only returned three centerlines and zero mapped lines. Intersecting the same rectangle returned 13 and six respectively. None of the six DCP lines provided an old name. CSCL segment 9130 measures 260.2266 ft. Subtracting half the two mapped street widths (70 and 60 ft) yields 195.2266 ft, within 0.014 ft of CP417's north face and 0.567 ft of its south face. The CSCL widths (35 and 30 ft) instead give 227.7266 ft. These are competing nominal definitions. Close arithmetic on one face cannot recover curbs on either.

## Visual review and replay

I inspected the R1AJ final Queens plan views with 1924/1924 and the 2026 records over 1924, 1951, 1996 and 2024. The corner selection is absent in the first and outlined over the pale band in the second. The 1951 contrast remains too poor to pick its door. Later roofs resolve a narrow run of neighboring structures. The orbit view presents later massing over 1924. In the shelf at zoom0 the 1920 table lists Fourth from Broadway to Jamaica. At zoom2 the plotted apparent band intersects the south building center and misses its adjacent center. The address and width checks do not settle that offset. No boundary adjustment follows.

[Receipts](../../research/r1/thirtyseventh/queens/receipts.json) include failed searches. The bounded catalogs did not yield assessment map 696, LP 1257, a signed number conversion or opposing curb stations. The eight initial Internet Archive queries had zero results, the LOC map requests and Queens bureau page were blocked, and two large page requests exceeded the ceiling. Null hashes mean no retained response. A digest of an HTTP error verifies only the response. Seek the original assessment paper and a separately dated street section before revising the hold.

From the repository root with pyproj and the private response cache available, run

```sh
d=research/r1/thirtyseventh/queens
python "$d/replay.py" /workspace/scratch/ak-qn /workspace/ChronoNYC-R1AJ/QA
```

This checks the four design pins, cached hashes, exact observation keys and local files. Project WGS84 into UTM 18N, dot against the end-to-end CSCL unit direction, reverse station for north arms and retain offsets positive left of digitization. The bounded public.py collector targets a fresh scratch directory only. Mutable services may change. Preserve earlier receipts. Legacy locators reference specific underlying measurement tables, including failed tests. They confer no historical acceptance.
