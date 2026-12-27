# R1AJ • Reading the Arch and separating two Charlotte closures

**Preserve the geometry and date holds.** An 1893 plate gives another view of the panels on the Arch piers. The outer masonry on the left is too pale for a tight fit. Three sign records distinguish a school-day play closure at Crotona Park East from the documented remapping south of Boston Road. The deed index supplies separate 1980s address controls for 1500, 1510 and 1565. None transfers an early building to a later footprint.

[Design](../../research/r1/thirtysixth/pilots/design.json) · [Marks and survey rule](../../research/r1/thirtysixth/pilots/marks.json) · [Numerical replay](../../research/r1/thirtysixth/pilots/result.json) · [Receipts](../../research/r1/thirtysixth/pilots/receipts.json) · [Open observations](../../research/r1/thirtysixth/pilots/review.csv) · [Citations](../../research/r1/thirtysixth/pilots/trace.csv) · [Scope](../../research/r1/thirtysixth/pilots/scope.csv)

## Brooklyn • A second view before the crown

[The Eagle and Brooklyn, volume I, proof edition, p.194](https://archive.org/download/eaglebrooklynrec01howa/page/n368_w1100.jpg), Henry W. B. Howard, editor, Arthur N. Jervis, assistant, Brooklyn Daily Eagle, [1893 imprint](https://archive.org/download/eaglebrooklynrec01howa/page/n10_w400.jpg). Allen County Public Library Genealogy Center via Internet Archive. The edition was published in the US before 1931. Use the unchanged scan privately with credit. No public release. The file is 1152 × 1655 px, SHA-256 `0fd51519301a3e15caf41609c1820cf42c4e785402dd1ad7cd91b2ae144c9ec9`. Upper picture and caption occupy approximately x156 y112 w723 h620. The page selector uses the scan index. n240 and n304 actually gave printed pp130 and 162. The page-number file was blank, n7 was nearly blank, and the proper title appears on n10.

The reserved frontal search yielded a distinct printed view. The photographer, exposure date and reproductive process remain unknown. It can test the visible silhouette, without qualifying as a calibrated photograph or an untouched negative. Unlike the 1894 captioned Parks view used in [R1AI](R1AI_EXECUTION.md), this view fills the frame with the Arch. The opening cuts the skyline differently. A figure stands by the right base. The rear plane inside the right passage is visible. The much later Nelson south and north prints have a different crown. Reuse of a common drawing or retouched photographic source cannot be ruled out.

* **Reading corrected after independent review.** The first reading in `marks.json` labeled x295, 336, 716 and 752 as shafts. They fall near the panels. In the enlarged print the circles sit between three apparent shaft positions per face, particularly visible on the right near x697, 735 and 773. The upright Parks crop at x1350 y1240 w720 h200 also shows three light shafts framing two bays per pier. LP-0821 describes carved medallions between engaged columns. This is a local count in one visible stage. The correction leaves the original marks frozen as rejected evidence and does not change the separate four edge measurements. The two foreground entrance columns in the Parks plate, the 1895 duplication proposal and later four freestanding shafts are different subjects. Do not count those as additional engaged shafts.
* The Eagle chronology records an October 21 ceremony. Its overview describes decoration still incomplete and calls the structure marble. [Parks 1463](https://data.cityofnewyork.us/d/6rrm-vxj9) gives 21 October 1892 and granite. [LP-0821](https://s-media.nyc.gov/agencies/lpc/lp/0821.pdf) also gives granite. Keep the material disagreement visible. Taft’s [1903 account](https://archive.org/details/historyofamerica00taft) p.351 distinguishes the two pier groups from the quadriga and later names Horse Tamers at a different entrance. These accounts cannot reconstruct the exact installation sequence.

### Width challenge

The design preceded retrieval. I froze the source marks after inspecting the plate and the R1AI displays, before evaluating the new ratios and extracting airborne returns. This is an independent source challenge with known model results. Neither the view nor its observers are blind. At native row 500 I read x256, 400, 612, 779. The left outline depends on extending a very faint edge between the visible band and base. The far jamb inside the right passage has similar uncertainty. In order, the visible spans are 144, 212 and 167 pixels. The flank ratio is 0.862. It cannot support a symmetry correction.

| Reading | Apparent opening fraction | Interpretation |
|---|---:|---|
| Eagle 1893 | .40535 | Clear gap, not a coplanar width |
| Independent ±2 px per endpoint | .39469–.41618 | Too narrow for the washed-out exterior |
| Independent ±6 px | .37383–.43836 | Includes the catalog fraction |
| Independent ±12 px | .34369–.47295 | Admits both displayed variants |
| Wrong-edge control at x276 | .42147 | Substituting a shaft edge can mimic the 1894 result |
| R1AI Parks plate | .42448 | Reported study value at another viewpoint |
| Catalog 35 / 80 ft | .43750 | Matching LPC dimensions may share documentation |
| R1AI native desktop / phone | .44595 / .43548 | Different raster quantization of the same study |

The 16 signed perturbations per magnitude test endpoint choice, without modeling perspective. Treating the visible opening as a coplanar 35 ft ruler would imply 86.34 ft overall, ranging 74.00–101.84 ft under the wide perturbation. That estimate fails the common-plane requirement. It is unsuitable for resizing.

I inspected the desktop JPEGs and phone canvases in R1AI QA/facade, build 43cd1ed1, through 1892 → 1901 → 1892. Both early views recover the plain upper edge. In the later study simple projections replace sculpture. Each flank shows one dominant shaft-like vertical relief at this view, losing the three visible shafts, intervening panels and relief detail. The background is explicitly 1924. The render is orthographic and cannot replicate the return visible in the print. The replay compares the JPEG and PNG bounds separately using their proper digest fields after first testing the wrong field. It recomputes all 90 color-threshold rows, including the 30 ambiguous high-cutoff rows. No exposure, shadow or rail tie survives this check.

### Independent upper envelope

Two previously acquired NOAA surveys provide a physical check independent of the print. Their packets have been used before. [Measurement code](../../research/r1/thirtysixth/pilots/measure.py) traverses the EPT hierarchy for a 24 m buffer around Parks 1463 and verifies each cached hash. Both packet sets are complete for the fixed window. X follows the positive desktop right direction at 0.125 radians in projected EPSG:6347 axes, without correcting grid convergence. The ±18 m by ±11 m half-window stays fixed at the asset point. The ground medians at 17–24 m radius are 42.95 m and 42.92 m. Only non-withheld first returns enter the high samples.

| Survey | Above 18 m | Full lateral span | p1 to p99 | p1 to p99 above 20 m |
|---|---:|---:|---:|---:|
| 9306 | 1,791 | 27.403 m | 25.612 m | 24.507 m |
| 4920 | 541 | 26.530 m | 25.131 m | 24.022 m |

At 15 m the central spans are 25.618 and 25.130 m. At 18 m the percentile limits are −15.61 to +10.00 and −15.17 to +9.96 m. Both tails are present, offset toward one side of the catalog point. The 20 m results bracket 80 ft (24.384 m). Selecting that cutoff after inspection could invite false agreement. Upper projections, ornament, grid angle and catalog centering matter. Only 12 and two low first returns fall in the entire 4–9 m band, with none in the central ±3 m. Those counts cannot resolve the shaft section. The required independent opening survey is still missing.

## Bronx • Which stretch closed?

NYC DOT [sign orders](https://data.cityofnewyork.us/d/qt6m-xctn) yielded 1,525 on Charlotte and 748 on the two adjoining approaches under the bounded predicates. The historical rows carry present-day descriptions and reconstructed coordinates. Exact order dates are administrative dates.

* S-056691 records Tuesday, Thursday and Saturday 11 am–2 pm sanitation parking limits in 1958 at 40 and 135 ft from Boston Road toward Crotona Park East. In 1973 S-265725 associates both sanitation and school restrictions with three offsets from Crotona Park East. Two entries can occupy one coordinate. S-874677 in 1991 records three school restrictions. Order S-265361 dated 1974 even describes a Boston Road bus sign revised in 1992. Its lettering cannot be applied backward to date a stop or a former rail service.
* The 1973 order uses side E, offsets 20, 126 and 240 ft. The 1991 order uses N, offsets 34, 138 and 252 ft. Their first-to-second and second-to-third point distances are 105.95 and 113.53 ft versus 103.74 and 114.18 ft. Projecting each paired point difference onto the normal of the 1973 endpoint line gives 29.14, 29.48 and 30.74 ft. Along that line the differences are −4.09, −6.30 and −5.65 ft. Similar ranges therefore do not justify summing signs or transferring poles. Opposite curbs and a change of geocoding convention both remain possible.
* SC736882 dated October 10, 1980 lists three warning directions at Boston and Charlotte with the same coordinates. C-866846 dated December 4, 1990 lists a west-facing play closure sign at Charlotte and **Crotona Park East**, 11 am–1 pm school days. The same legend recurs in 1998 and 2004 without coordinates. These records do not establish a full closure, reopening, or a specific school door. The 1974 map and 1984 bollard account in [R1G](R1G_PILOTS.md) concern the stretch **south of Boston**.
* [DEP service records](https://data.cityofnewyork.us/d/erm2-nwe9) distinguish a reported basin repair on the East 170th–Boston segment from a duplicate notice. September 22, 2020 and November 19, 2023 delimit reporting and administrative closure. The June 25, 2023 record says the problem had already been reported. It does not identify the earlier ticket. The local inventory window yielded six basin points. Neither the inventory nor the service records supply a unique link to the schoolyard drains or the old easement. The 51 street permit rows cannot replace an as-built drainage sheet.

### Additional check on the earlier address notes

After freezing the ten new rows I checked NYC ACRIS [legals](https://data.cityofnewyork.us/d/8h5j-fqxa) against [master records](https://data.cityofnewyork.us/d/bnx9-e6tj) solely by document ID. The bounded index returned 72 rows for 71 documents. Seven pre-1990 DEED matches are retained in result.json. No party fields or signatures were requested. These are address controls on existing notes, outside the new observation count.

| Block 2966 | Document date | Recorded | Index control |
|---|---|---|---|
| Lot 17 · 1500 Boston | 18 Nov 1982 | 6 Jan 1983 | FT_2440000570644 |
| Lot 23 · 1510 Boston | 15 Aug 1985 | 20 Sep and 29 Oct 1985 | FT_2170000624717 and FT_2460000627146 |
| Lot 32 · 1565 Charlotte | 21 Nov 1985 | 30 Dec 1985 | FT_2130000631013 and FT_2140000631014 |

The two 1978 lot 17 DEED rows have no street numbers. Repeated document dates do not provide independent building histories. Street names in the index may be normalized. The historic building-loan calls, 1506 subdivision and 1977 proxy remain unresolved without the recorded survey schedules. No Boston Road track plan or executed Eastern Parkway east-track extension was recovered.

## Review and replay

[Individual classifications](../../research/r1/thirtysixth/pilots/scope.csv) use exact observation keys. The Bronx has 63 site, 20 district, eight proposal, nine rejected and six unresolved observations. Brooklyn has 82 site, five district, 11 proposal, seven rejected and seven unresolved. Each of 208 earlier and ten new notes has a reason. A site note can document a local measurement failure without authenticating geometry. I chose rejected where the tested inference itself failed, unresolved for competing identities without decisive exclusion, and proposal for authorization or intent alone. Thus the 1896 operating record remains local even though its additional east track was only proposed. The west park filtration estimate is a proposal outside the street study. No scope closes a question.

Run `PYTHONPATH=/workspace/scratch/r1h-atlas/lib python research/r1/thirtysixth/pilots/replay.py` in the project environment with the private caches. The script checks 47 retained responses, two negative receipts including an unsupported ACRIS field corrected on retry, the NOAA packet hashes, frozen decisions and prior screenshots. Legacy links are header-only. No public assets, edits to prior data, uploads, contact or historical approval.
