# Independent review of 23 census map comparisons

**29 December 2026 UTC · Private R1 · All historical geometry remains open**

I checked the [23 readings](../../research/citywide/sheets-south.json) against the [archive URLs](../../research/citywide/census-index.json), [source hashes and crop boxes](../../research/citywide/sheets-images.json), and the original inspection notes for [Bronx](CITY_BLOCK_BRONX.md) and [Kings and Richmond](CITY_BLOCK_MAPS_SOUTH.md). All 23 matched by filename, hash, crop and window. I then inspected the browser captures individually. Each strip places the census map on the left, the 1951 aerial in the middle and the corresponding orbit on the right. The orbit repeats the aerial underneath the model. A mark visible in both panels can be a single observation.

Replay a row using `#pair/BX04/1951/photo` with the indicated key and switch to 3D. I confirmed the final private `City-atlas.html` build `c94ed4ddee00` reproduced all 23 JPEGs from the reviewed build `5070d415b0f3` byte for byte. Each JPEG matched its capture receipt. The revised BX04 title and BK01 wording agree with the visuals. To compare a later build, sort these 23 keys alphabetically and hash the UTF-8 lines consisting of key, one space, lowercase JPEG SHA-256 and a newline. The resulting SHA-256 is `7f7e95001704eadbaed3be8659646a24b8b03ef74843e5dc655ace106b52a31c`. The [capture script](../../scripts/qa_city_sheets.py) also checks plan counts. The strips do not include a separate plan image.

## Bronx

| Key | What the comparison supports | Next independent check |
|---|---|---|
| BX01 | A straight western edge on Hart Island broadly follows the pale shore. Three volumes are logged. They are hard to distinguish at strip scale. See the Explorer checks below. Parallel bands alone carry no identification. | Inspect the shoreline against a dated hydrographic survey. Keep the interior out of scope. |
| BX02 | Branches in the flats are plausible context. A bright diagonal separates channels in the aerial and remains flat in orbit. The pierhead line does not locate it. | Find a dated crossing plan with both approaches and a pre-fill shoreline. |
| BX03 | Woodlawn is labeled. The paired lower-right loops survive the tilt as image detail only. The district map lacks those paths. | Compare an independently dated circulation plan at the two loop junctions. |
| BX04 | The curved rows follow Crotona Park East near Charlotte. The aerial has long ranks where only isolated masses rise. Neither 804 nor the curve places 1519. | Check a dated frontage survey against the separate address reference on printed page 274. |
| BX05 | The bright upper circle and dark lower oval are distinct. Branched model wings frame the lower oval, leaving the identification of the mapped junction unresolved. | Obtain detail map 130 and a dated Parkchester site plan with both features. |
| BX06 | Curves join a straighter approach at Ferry Point. A bright ring off to the left remains separate from the few raised elements. | Compare the ramp branches with a dated bridge approach drawing before interpreting the ring. |
| BX07 | The two projections on the left support the northern island comparison. The large raised footprint near the top cannot be derived from label 482 or the outer pierhead marks. | Test the projection spacing against a dated landing plan. Exclude the southern island marked 483. |

I recomputed the [Charlotte junction fit](CITY_BLOCK_BRONX.md) from the published coordinates. The six withheld intersections give 33.36 m RMS error. Fixing the scale at 2.024 reduces this to 17.55 m, still larger than a 40 ft frontage. Two southern controls lie below the pilot frame. These values depend on the extended aerial and visual picks. The strip alone cannot reproduce them.

## Brooklyn

| Key | What the comparison supports | Next independent check |
|---|---|---|
| BK01 | The dark diagonal sits at upper left. Parallel bands occupy the upper middle and right. Most remain flat, while the visible masses cluster along the lower edge. Basin strokes give no individual roof match. | Register a dated yard plan using a basin corner and two street junctions. |
| BK02 | The oval fork and library label orient the pale curves below the junction. A broad raised cap conceals them. The Arch height and any rail alignment remain unresolved. | Seek a dated library roof plan, an independent shadow control and separate transit engineering sheets. |
| BK03 | The cemetery label and borough limit support orientation. The transition between curved and straighter routes is visible. A dark lower patch has no clear map counterpart. | Compare a dated path plan with the bend on the right edge. |
| BK04 | Orthogonal lines cross winding channels. A vertical discontinuity interrupts the lower-right channel. The parkway is a wider reference, and the tilt adds no height. | Inspect overlapping flight frames and a street opening map before treating lines as streets. |
| BK05 | The break between mottled grounds and rows of roofs is clear. The dense raised rows do not resolve the folded eastern map edge. | Check the corner at Canarsie Avenue against a dated block plate and a second boundary control. |
| BK06 | The broad pale cap left of center spans multiple contrasting marks beside branching roads. The reservation outline cannot settle their number or shape. | Compare the 65 outlines and 55 volumes with a fort site plan showing dated roof divisions. |
| BK07 | The oval and pale clearing remain exposed below the broad road. The map shows a bend near West 15th but gives no direct match to either feature. | Trace two creek crossings on a dated drainage or harbor plan. |
| BK08 | A vertical strip turns abruptly white. The mapped runway crossing lies beyond what the small frame can confirm. The raised view is flat. | Compare adjoining flight frames with an airport paving plan and a second runway intersection. |
| BK09 | The Brooklyn coverage note is legible. The vertical seam and mottled texture supply no fixed point for assigning an island. | Locate a named channel junction on a dated nautical chart with tidal information. |

## Staten Island

| Key | What the comparison supports | Next independent check |
|---|---|---|
| SI01 | A straight division separates close modeled rows on the left from open ground and winding paths. The fold cuts the Snug Harbor label. | Check an institutional grounds plan for the exact edge and the paths east of it. |
| SI02 | Several parallel streets and breaks in tree cover survive in orbit. The central strip cannot be named from Van Name Avenue and the fold alone. | Find two cross streets and a dated vicinity plan including the cemetery corner. |
| SI03 | The horizontal break cuts the angular enclosure. The raised perimeter follows its broad shape but obscures the seam. The map leaves the interior open. | Test against an unseamed aerial and a dated fort plan with corner dimensions. |
| SI04 | A straight diagonal bounds open ground below small roof rows. The field label supports a local comparison. Orange 227 sits in neighboring street blocks. | Check a dated airfield plan for the edge buildings and compare both road bends. |
| SI05 | The pale bank and dark channel curve together. The short bars on the left remain image marks. The green line runs through the channel and cannot locate its bank. | Compare a dated hydrographic survey at a known tide and a second bend. |
| SI06 | A dark diagonal separates streets. The tilt exposes the corridor between scattered masses. A marked line beside Amboy Road alone cannot establish the precise rail segment. | Locate two crossings on a dated railway valuation plan. |
| SI07 | An oblique street at upper left and a pale gap at right persist between scattered masses. The Amboy bend and Bethel label provide wider context only. | Verify the Clarendon intersection and a second street orientation on an independent plate. |

### A distinction visible on the full Richmond map

On [Richmond sheet 1](https://nara-1950-census.s3.amazonaws.com/1950census-maps/New_York/Richmond/16-a2-025-04459a.jpg), inspect native pixels (4350,5980) through (5670,7100). The special enumeration list identifies Snug Harbor Home as 43-29, Fort Wadsworth Army Base as 43-214 and Miller Field Army Base as 43-228. Keep these distinct from the 28, 213 and nearby 227 on the three map details. The footer at (6670,6970) through (8210,7340) dates this duplicate of a 1950 office map to **24 September 1952**. That date applies to this copy only.

BX02, BX03, BK04, BK08, BK09 and SI05 report zero volumes. Their tilted images preserve useful visual context and provide no evidence of building heights. All 23 comparisons remain subject to the [source and scope limits](CITY_SHEETS_SOUTH.md).

## Sparse geometry in Explorer

I opened `City-atlas.html` at the three 1951 pair links and switched to Explorer, 3D and the dated filter. I tested 1951 and 2024 at 1360 × 985 with a mouse and 390 × 844 with Chromium touch emulation. Each case started at Fit. I clicked or tapped visible marks, then tested rotation and zoom. I repeated the touch selections on a fresh run after dragging and pinching. The canvas measured about 359 CSS pixels across on the mobile layout. The tests produced no console or page errors. Exact automated taps establish that the targets respond. They cannot establish comfortable use on a physical phone.

| Explorer window | 1951 | 2024 |
|---|---|---|
| `BX1071` · Hart Island | Three tiny pale caps sit at the lower edge. All three can be selected separately, including after orbiting. They are easy to miss in the 320 px strip. | The same three targets persist. Two outlines reach the window boundary. Their sizes and common 1912 attribution cannot establish what the long pale interior marks represent. |
| `BX1091` · Ferry Point | All three respond. The two orange records lie near opposite edges and the green round cap sits beside the diagonal. The bright ring left of the road is a separate image feature. | The green round cap and a clipped shape on the right respond. Three outlines yield only two volumes. The remaining outline lacks a height. |
| `SI0291` · Fresh Kills | The orbit displays a flat aerial and explicitly reports zero volumes. A tap over the parallel bars selects nothing. Tilting cannot resolve channel depth, buildings or grade. | Eight volumes cluster mostly along the left edge. I selected two distinct records, including a small detached shape. The repeated 1955 attribution needs separate dated evidence. The diagonal crossing remains image detail. |

For a repeatable mobile check, drag from the center roughly 23 CSS pixels right and 13 down, then widen a centered two-finger pinch from 100 to 122 pixels. With the resulting zoom near 0.897, the three BX01 hits clustered within 22 pixels along the lower edge. Use larger controls or a list for any workflow that depends on choosing one reliably. Private screenshots and hit logs are in `south-tests/` beside the release directory, including `390-post-result.json` for the post-orbit touches.

### Replay the sparse checks

Run the [Explorer replay](../../scripts/qa_sheets_south.py) against a private build with its companion JSON receipt in the same directory. Use the private sheet directory for `S`.

```sh
python scripts/qa_sheets_south.py "$S/release/City-atlas.html" "$S/south-tests"
cd "$S/south-tests"
sha256sum -c SHA256SUMS.txt
```

The [count receipt](../../research/citywide/sheets-south-tests.json) lists each area and date once. Each of three passes checks the same outline count, volume count and ordered selection results. A null hit tests a point on an empty plane. The script verifies the drag changed azimuth, the pinch or wheel increased zoom and each Explorer page fit its viewport. The checksum list covers the 42 canvas screenshots and three private logs. Chromium versions and renderers can change screenshot bytes.

To repeat by hand, open the code in Explorer, select 1951 or 2024 and use Fit in 3D. Read each point as fractions of the canvas width and height from its top left. The code preserves the original pixel measurements.

| Window | 1951 targets | 2024 targets |
|---|---|---|
| Hart Island | (0.472, 0.784), (0.490, 0.794), (0.521, 0.799) | Same three points |
| Ferry Point | (0.537, 0.244), (0.596, 0.512), (0.663, 0.681) | (0.596, 0.512), (0.809, 0.650) |
| Fresh Kills | (0.250, 0.407) should select nothing | (0.253, 0.504), (0.290, 0.396) |
