# Ten challenges to the early map comparisons

**All ten cases remain open.** The strongest model discrepancies are the flat roof rows at Charlotte Street and the raised rows over a pale tract in Astoria. The strongest wording risk is at Flatlands. The thin straight photographic stripe is real, but its precise origin remains uncertain. No date, height, historical reconstruction or release is approved here.

I inspected the [five-panel captures](../../scripts/qa_city_early.py) against the [Manhattan and Staten Island](../../research/citywide/early-west.txt), [Queens](../../research/citywide/early-east.txt), [Bronx](../../research/citywide/early-north.txt) and [Brooklyn](../../research/citywide/early-south.txt) notes. Each strip shows map context, the matched crop, the 1924 aerial, dated outlines and the tilted view. Directions refer to the north-up image. Counts are selected outlines / raised volumes. The two map panels share one source, the last three share a photograph and the final two share registry records.

The [1891 Harlem and 1898 Brooklyn and Staten Island sheets](../../research/citywide/early-sources.json) are generalized at 1:62,500. Their issue years differ from the underlying survey dates. [Registration checks](CITY_SURVEY_REGISTRATION.md) test the reprojection. They cannot establish lot boundaries, the dates of individual exposures or changes between surveys.

## Four pilots

| Window | What survived the challenge | What to check next |
|---|---|---|
| Union Square · 98 / 97 | The rounded enclosure and light oval correspond broadly. The white line cuts through the northern half. The note about tall perimeter blocks misses a gap. Dark roofs southeast of the oval stay flat. | Mask the stripe. Compare the southeast wedge in an independently dated block atlas and street view, matching two intersections before tracing any predecessor. The single missing height belongs to retired DOITT 222613 north of the wedge. |
| Astoria · 33rd Street and 31st Avenue · 213 / 212 | Paired lines and contours give no lot-level answer. The overlay crosses light ground and paths low in the aerial. Current BINs 4008914 and 4008915 lie about 46–47% across and 84–85% down. Both carry 1921 and 10.38 m in the register. | Both are street-side neighbors on [block 623, lots 56 and 57](CITY_ASTORIA.md). Test front and rear permits separately against a dated lot plate and overlapping flight. The missing height belongs to a different record near the top. |
| Charlotte Street · 6 / 6 | The blue line and curved route cross near lettering. Repeated roof bands inside the bend and at lower right remain flat. All six selected records have heights. This is a real coverage gap even with a successful 3D draw. | Match the bend and the large northern roof to a dated block atlas. Test a retired-footprint search along both southern rows. Do not use the line under the lettering as a building anchor. |
| Eastern Parkway · 50 / 49 | The blue circle and pale ring both sit north of a smaller dark mark. The Arch, BIN 3347227, retains a plan outline only by design. All 50 records have a height. The separate large candidate on the eastern wedge lacks a convincing broad roof below it. | Keep the Arch control intact. Check BIN 3259310 on an independent construction plan and dated photograph. For shadow work obtain a separate object with known height and observation time. The blue mark alone cannot supply that control. |

At Union Square and Eastern Parkway, [three earlier mark comparisons](CITY_EARLY_MAP.md) differ by roughly 49–71 m. A visual resemblance cannot justify shifting a whole sheet. The [Manhattan and Queens review](CITY_PILOT_MN_QN.md) and [Bronx and Brooklyn review](CITY_PILOT_BX_BK.md) identify the same pilot gaps in the earlier reader. Their reuse of these images limits corroboration.

## Two Brooklyn windows

| Window | Reading and limit | Specific next test |
|---|---|---|
| BK1201 · 158 / 158 | Ticks cross diagonal strokes. The aerial shows a branching corridor and triangular junction on the right. Several dark strips nearby could be mistaken for the mapped line. The small crop cannot distinguish routes by name or use. | Extend to the next two crossings on a dated transport plan. At the western approach check BINs 3017940 and 3017938 against the roof sequence, keeping their reported 1920 starts provisional. |
| BK1801 · 282 / 282 | The fine blue curve bends between contours. The nearly white horizontal stripe cuts across the aerial diagonal and continues through the adjoining grid. An image artifact is likely. Calling it a known seam goes beyond the evidence. | Compare an overlapping exposure and the mosaic index before assigning a cause. On the pale ground below it, check BINs 3217671 and 3217672 near 68% across and 40–41% down against an independent lot plate. |

## Four sparse 1924 views

| Window | Reading and limit | Specific next test |
|---|---|---|
| BX0491 · 1 / 1 | A ticked line traverses blue hatching. The aerial oval and curved dark stand remain flat. The one volume is BIN 2090416 at the very top, away from both. | Match crossing angles and the stand edge to a dated 1920s park plan. Keep the [much later deck evidence](CITY_DECK.md) separate. |
| BX1004 · 0 / 0 | A hook enters blue hatching. A broad dark bend reaches the aerial's lower left, with many finer pale branches. A one-to-one channel match is unresolved. | Compare the fork sequence with a contemporary shoreline chart and record tide or survey conditions where available. Four records have no start year. The earliest recorded start among the others is 1969. |
| SI0202 · 0 / 0 | A narrow blue line winds across hatching. The aerial has several possible matches, interrupted by a conspicuous tonal step on the east. No boundary should be inferred along that step. | Trace each side on adjacent exposures and compare an independently surveyed drainage plan. The earliest reported start is 1925 and seven records lack start years. |
| SI9561 · 0 / 0 | The star and small blue oval correspond loosely to an angular perimeter and a dark patch on opposite sides of the bright stripe. The perimeter is visible despite zero dated outlines. | Check the enclosure on a dated Fort Wadsworth plan and a second view. All eleven records share a 1931 start, including BIN 5157556 at the northern enclosure. Investigate whether those dates describe the structures or a shared inventory convention. |

## Reproduction checks

- Read the 1924 WebP in the private reader at native size, convert to 8-bit grayscale with Pillow and flag rows with at least 85% of samples at 245 or brighter. Zero-based rows are 330–344 of 896 at Union Square, 69 of 256 at BK1801 and 152–156 of 256 at SI9561. These are threshold-dependent review masks. At SI0202 the largest adjacent-column fall in mean brightness is 90.68 levels from column 195 to 196 of 256.
- For the register checks use the [restored seven-date payload](../../scripts/city_field_recover.py) with the [dated selector](../../viewer/city-compare.js). Current starts must precede 1924 with no recorded end. Retired starts must precede it and ends must follow it. A zero count can result from this filter even when every underlying record has a height. The register cannot supply an independent 1924 height measurement.
- All ten draft JPEGs matched the verified reader captures byte for byte. To reproduce the comparison, concatenate the lowercase SHA-256 hex strings of the ten JPEGs in table order without separators and hash that ASCII sequence. The inspected sequence gives `0cc764f7fda4774e54eebd50d3d90391785c8a54152cc348317458694e443342`.
