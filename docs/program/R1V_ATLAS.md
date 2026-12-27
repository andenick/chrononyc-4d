# R1V · Which line crossed where?

The Astoria elevated passes **two street intervals west** of the study corner. Union Square needs **three underground station identities plus separate surface evidence**. Keep the transit geometry held. This is an archival and positional challenge to the R1U source layers, with zero accepted reconstructions.

## Evidence order

The [frozen design](../../research/r1/twentysecond/atlas/design.json) separates date, route, location and operation. I inspected period pages before comparing their predictions to street intersections, MTA coordinates and the R1U windows. Historical sources establish topology. Modern coordinates test mistakes in identity and scale. Neither determines historical XYZ. The [receipt ledger](../../research/r1/twentysecond/atlas/receipts.json) gives literal URLs, cache IDs, times and SHA-256s. P10 and P11 reuse previously cached commission OCR. P11 page images are new visual checks. Page numbers below are printed numbers unless prefixed n. Scans and OCR of the same publication count once.

US publications through 1929 below are public domain in the US by publication year. Only underlying historical facts and receipts are included. Scans via Internet Archive and modern NYS open-data extracts stay private, without any assumption of redistribution rights for packages, modern map layers or MTA graphics.

## Union Square

* **1904.** IRT4, Interborough Rapid Transit, *The New York Subway, Its Construction and Equipment*, University of California Libraries, n37 p34 lower photograph shows the 14th Street express platform and stair rising to the mezzanine between structural supports. The upper beaver illustration belongs to Astor Place. Reject that ornament here. P10, 1916 Public Service Commission First District report, OCR lines 2664–66 gives October 27, 1904 for first subway operation, no timestamp for this photograph. IRT4 n43 p40 describes exposed rock west and 15 ft of sand over sloping rock east at Fourth Avenue. The adjacent duct detail supplies no site section. Lines 1654–60 place two working electric conduit tracks and partial curbside horse tracks **north** of the square. Do not transpose their count to East 14th.
* **1917–18.** P11 First District report for 1918, inspected n276 p254 and n308 p282 side by side. Track installation dates the Manhattan Bridge–Union Square opening to September 3, 1917. The Canal Street connection account specifies trains from Brooklyn Fourth Avenue to Union Square on September 4. They describe different components. Use service by the 4th and hold first public train time. January 5, 1918 is the extension to Times Square and Rector (lines 4577–91). Lines 15786–15823 put the Fourteenth Street–Eastern line **below** both Broadway and Fourth Avenue subways, with the Broadway undercrossing unfinished. Sixth Avenue's elevated connection is elsewhere.
* **1924–28.** TC5, Transit Commission 1925 report (1926 legislative document 26) n16 p13, June 30, 1924 partial operation of the Fourteenth Street–Eastern subway, in Brooklyn context. Independent check RED, Interstate Map Co., *New Red Book*, Columbia Libraries. The scanned n2 copyright 1924–25 overrides the apparent 1922 catalog date for dating this guide's statements. N187 lists Sixth Avenue → Union Square → Third Avenue → First Avenue → Bedford through to Montrose. N188 and n191 distinguish East Side express and Broadway service from other 14th Street stops and Brooklyn Union Street. N183–184 separately list a **streetcar** crosstown on 14th via Avenue A and Essex to Delancey. Hold any precise opening-day scene. TC8 1928 report (1929 legislative document 40) n15–16 pp12–13 separates the July 14, 1928 Montrose extension from temporary Union Square transfer stairs. Expected 1929 work cannot date a finished entrance.

## Astoria

P10 lines 13373–96, 14078–97 and 19528–31 identify the elevated via Jackson and Queens Second Avenue, Broadway and Grand among the stations, with power work still in progress. EL49, *Electric Railway Journal*, February 3, 1917 n572 p223 lower left, records IRT operation beginning **noon February 1** from Queensboro Bridge Plaza to Ditmars on the three-track elevated. Despite the forward-looking headline the body reports operation. EL50 OCR (decoded character offset 1863460, normalize spaces) “Another New York Rapid Transit Line Opened” dates the Manhattan Second Avenue connection over Queensboro Bridge to July 23. Do not infer through-service patterns from the earlier opening.

RED n189 lists Beebe, Washington, Broadway, Grand, Hoyt and Ditmars. The adjacent 14 and 15 are time figures. No intervening stop is listed between Broadway and Grand. N185's Second Avenue **Astoria Line** runs via Astor Place to the 92nd Street ferry in Manhattan. It cannot place surface tracks on 31 Avenue in Queens. TC5 lines 2286–90 and 50112 describe BMT service improvements and joint operation by the Interborough and New York Rapid Transit. A “Queensboro Subway” service label cannot prove an underground structure here. TC8 lines 12809–11 refer to stored cars removed from the structure without assigning them to this crossing. Broadway / Grand versus Broadway / 30 Av is an ordered correspondence to investigate, insufficient to fix a historical station footprint or a street renaming date.

## Modern adversarial check

I intersected expansion street polylines, transformed MTA station master 39hk-dx4f and entrance inventory i9wp-a4ja (2024) to local EPSG:32618 metre offsets and tested two retrievals, one by complex ID and one by spatial bounds. These are independent of the archival accounts. The two MTA tables may derive from related data and different vintages. Distances below are diagnostic, rounded from GIS calculations, with no survey confidence.

* Manhattan's E 14 St crossings with Broadway and Fourth Avenue are 84.73 m apart. Complex 602 station 15 (Broadway R20) lies 99.91 m from the Broadway crossing, while 117 (Canarsie L03) lies just **6.83 m** from it. Station 406 (Lexington 635) lies 25.83 m from Fourth Avenue's crossing. Nearest center would assign the wrong line to a hypothetical Broadway marker.
* Of nine entrance rows tagged 602, one names **34 St–Herald Sq**, 1,533 m from the Broadway crossing. The spatial query instead yields 12 Union Square rows. Four have station 12 and complex 607 with R20, while station 12 in the master is Herald Square R17. Two have 117 and 602 but R20 rather than L03. Six align on 406, 602 and 635. A shared entrance could serve multiple lines. The identifier conflicts do not invalidate coordinates by themselves. Require same-vintage joint keys and plans before exposing line-specific stairs. Keep the R1U entrance hold.
* At 31 Avenue, 31 Street crosses at (−134.17, +84.25) relative to 33 Street, 158.42 m apart. Modern elevated stops 30 Av (3, R04) and Broadway (4, R05) bracket the western crossing. They are 356.47 and 363.32 m from the target. Their straight chord misses 33 Street by 157.60 m. The nearest of ten stairs returned for those stops is 323.67 m away. Reject a station pin at the target or a line running along 31 Avenue. This test says nothing about local bus stops.

## Actual scene windows

I inspected ten fixed north-up R1U crops, preserving aspect and reducing to fit 500 × 475. Compare the 1924, 1951, 1996 and 2024 OTI layers to the 1947 USGS sheet layer, which is a map assembled from earlier surveys. No rescaling to fit observed features, line tracing or registration adjustments.

|Layer|Union Square south|Astoria across 31 Avenue|
|---|---|---|
|1924|Small elongated marks along 14th and open wedge beside the park. No resolvable tunnel or positive car ID.|Parallel dark band at left crossing oblique to the avenue. Two intervening rows of lots to the target, which has a bright corner.|
|1947|Large 46 and hatching obscure the wedge. Counting hatches as tracks would invent detail.|Repeated ticks on western corridor. Large letter O overlaps the interior grid. No station location from type.|
|1951|Dark fork of building shadows across Broadway, brighter eastern leg. Reject apparent track split.|Western band persists, but dark road surfaces elsewhere weaken contrast as an identifier.|
|1996|Island, lanes and vehicles visible with cleared ground south. No clear evidence of stairs connected below ground.|Several narrow parallel strips on the west contrast with zebra markings at the eastern junction. Strongest corridor check.|
|2024|Dark shadows and colored lane surfaces obscure the west. The east crossing still reads separately.|Broad linear strip west, open marked junction east. No overhead structure recognizable at 33rd.|

|Case|Prediction|Challenge|Failure|Decision|Risk|Needed|State|
|---|---|---|---|---|---|---|---|
|MN date|Single day|P11 pp254,282|3 vs 4|By Sep 4|Component mismatch|Train logs|Open|
|MN entrance|602 joins|Bounds|Extra and missing|Withhold|Wrong complex|Stair plans|Open|
|QN route|Astoria name locates tracks|RED n185|Ferry endpoint|Reject name join|Wrong borough|Route sheets|Open|
|QN placement|33 St elevated|1996 and station chord|158 m offset|Reject overlay|Wrong axis|Pier coordinates|Open|

## Replay

From repository root with Pillow, pyproj and Shapely installed, run in the private workspace.

```sh
d=research/r1/twentysecond/atlas
python "$d/check.py" /workspace/scratch | cmp - "$d/checks.json"
```

Optional second argument is an existing private output directory for the ten inspection JPEGs. Replay matched the JSON and all ten prior crop hashes. Checks include full image hashes and pixel rectangles from the scene box. Coordinates in crossings and stations end with x, y, distance to first crossing, distance to second. Entrance rows give station, complex, GTFS, stop, that coordinate tuple and disagreements with the master keyed by station. For archive page lookups use leaf n directly. Decode gzipped search text to Unicode before slicing by page-index offsets and verify printed numbers visually. The [review ledger](../../research/r1/twentysecond/atlas/review.csv) leaves all nine cells open.

## Independent review of the private transit book

I checked `viewer/transit.fragment.js`, `scripts/r1v_book.py`, the inherited split implementation and the built `ChronoNYC-R1V-Transit.html` with SHA-256 `67909b01f1fb3a31e6c7d2aac35e53d286fa7251b00721e565e6faec74fa230f`. I decoded the embedded data for both sites and recompressed the ten corresponding pinned R1U files independently using Pillow, preserving aspect ratio within 900 × 900, Lanczos, RGB WebP quality 86 method 5. All ten byte sequences matched exactly. Neither area includes a terrain experiment payload. Changing to either area hides the experiment and removes the previous probe source.

I inspected both 1320-wide QA captures, both areas’ full pages at 390 and 1440, all ten later-only phone frames and the 1951 MN and 1996 QN center splits. The supplied `QA/book/report.json` matches the book digest. Its ten MN and QN split tests show zero mismatches on both sides excluding the divider margin. This review used the existing captures.

* **Manhattan.** The 1924 white scan gap through the park is unmistakable on both layouts. The page flags 54 affected records. A full 1951 view resolves the dark fork at the southwest approach. Neither feature supplies track geometry. “By September 4” respects the two accounts. For greater precision, describe the platform photograph as **published in 1904** and specify that the six conflicts involve identifiers across MTA tables. A mismatched key alone cannot disprove a stair.
* **Queens.** The 1996 full view shows the parallel corridor across 31 Avenue west of the center. The broad band persists in 2024. The dates, ferry distinction and 157.6 m chord are consistent with the evidence. The 1947 letter O and the 1851 shoreline inset do not mark this station or corner. No historical rail overlay appears over the survey.
* **Discoverability issue.** A centered divider hides the diagnostic evidence in both cases. Using the street crossings above and the scene boxes, Broadway × 14th falls at about (155,259) in the 360 × 382 MN image. In the 360 × 369 QN image, 31 Street × 31 Avenue falls at (99,134) and 33 Street × 31 Avenue at (180,185), directly on the seam. The 1888–89 survey covers the western crossings at the default 50% share. These are approximate display coordinates, without historical alignment approval. For inspection select **1951** in Manhattan or **1996** in Queens and move the divider fully left (Home on the focused slider). Add this direction next to each challenge or provide a later-only control. Changing the year alone leaves the western evidence hidden.
