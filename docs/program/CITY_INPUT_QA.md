# Independent replay of the seven-date aerial inputs

The [frame audit](../../research/citywide/frame-qa.json) covers 262 NTA samples, four separate island details and four pilot windows. **File and crop checks passed. Some frames contain no usable imagery.** Pixel coverage and the reliability of dates must be reviewed separately.

## What was verified

* Reconstructed 1,890 source frames from 2,919 distinct tile URLs. Verified 2,887 image bodies by SHA-256 and checked 32 unavailable URLs against logged HTTP 404 responses. Of the URLs, 1,081 also matched earlier pins in the [four-date register](../../research/citywide/local.json) and [intervening study](../../research/citywide/intervening.json). These are separate file checks, without independent photographic provenance.
* Recomputed tile indices in row/column URL order, cropped the source pixels into RGBA arrays, checked coverage and near-white fractions and recorded a hash of the uncompressed pixels per frame. Decoded every staged WebP and compared its alpha with the original. A separate encode from each reconstructed source produced matching bytes. The year keys are layer labels. **2001 means the 2001–02 composite.**
* Checked the pinned DCP boundary payload, all 270 geographic bounding boxes, 266 NTA intersections and borough assignments, including Bronx membership for QN0151. The additional island windows use the parent NTA for their area fractions. They cannot by themselves identify historical island boundaries.
* Verified 540 current and retired building query URLs against the expected domain, dataset, fields, closed coordinate ring and 5,000-row limit. Matched query log hashes, returned row order, provider identifiers, height conversion, date fields, clipped coordinate ranges and listed omissions. All responses were below the limit. A bounded response does not prove that the provider has every building.

The independent XYZ projection matched **731,035 interior coordinate pairs** after rounding, counted once per distinct pair per drawn record. The checks excluded generated edge intersections. Of the drawn records, 43 current and two retired had no interior vertices to compare. The exercise checks the points that survived clipping. It cannot establish that every original part, hole or edge was retained. There are 21 windows without current geometry. Treat these as empty layer responses, never as proof of empty land.

## Highest-risk imagery

1. **Nine transparent frames.** Seven local windows lack pixels on their original dates. The two SI9591 island details also lack 1996 imagery. Their unavailable requests must remain distinguishable from transparent images returned by a working service.
2. **Seven partially transparent frames.** BK1501, QN0302 and QN1491 have 1951 gaps. SI9591-2 has edge gaps in 2001–02, 2006, 2008 and 2024. The [priority list](CITY_PRIORITY.md) details the three original partial masks.
3. **A tenth empty view looks complete to alpha tests.** MN1191 is entirely opaque white in 2001–02. MN1203 loses the bottom 177 rows, MN1292 the top 167 rows and MN0191 the rightmost 20 columns. MN0302 and MN1202 have lower-right rectangular blanks. MN1102 and MN1291 have white right-side intrusions. Exclude those regions from change and height controls. A simple full-row test misses several of these.
4. **Opaque seams also cross usable 1924 imagery.** The Union Square pilot has eight entirely near-white rows. BK1103 contains a printed credit across buildings. BK5693 shows intersecting bright bands. The report flags complete near-white rows or columns and frames above 4% near-white or pure black. This is triage. Snow, water, bright roofs and labels require visual separation.

## Independent visual checks

I inspected reduced contact sheets assembled directly from source tiles, with seven dates in order for the five windows below, all four pilots and all four island details. I also examined 22 suspect frames at source scale. Some repeat the contact-sheet set. These checks do not constitute individual visual review of every frame.

| Window | Evidence visible in the original sequence | Follow-up |
|---|---|---|
| MN1203 Inwood | A diagonal divides the view in 1924. Parallel marks fan outward on its right in 1951 and 1996. The 2001–02 white block obscures the fan. The lines recur in 2006 and 2008 and are partly shadowed in 2024. | Exclude the white block. Seek dated track plans before assigning use. |
| BK1704 East Flatbush | Narrow pale roads surround dark open blocks in 1924. A broad transverse band cuts across repeated roof rows in 1951. Its junction with the diagonal remains visible in all five later views. | Check opening orders and built roadway dates separately. |
| BX0901 Soundview | Faint lines cross pale ground above a diagonal in 1924. Repeated roof rows occupy that strip in 1951. A reddish linear element follows the lower corridor in several color frames. The composite has substantial color noise. | Avoid assigning a transit mode or material from color. |
| QN8491 Jamaica Bay | A winding channel in 1924 contrasts with a straight corridor through pale ground in 1951. A dark rectangular patch appears at upper right across the 2000s and 2024. | Check tidal and drainage records before tracing either water edge. |
| SI0107 Mariner’s Harbor | A dark strip along the left in both early frames becomes pale ground at lower left in 1996 and the composite. A large gray roof occupies the area in 2006 and 2008. It appears nearly white in 2024. | Test the footprint with dated construction records. Roof brightness cannot establish replacement. |

In the detail frames, two western projections remain discernible beside the northern Brother Island in several views. A separate bright point lies north of the smaller southern island in 1951 and subsequent frames. The Staten Island pair differs in plan, with one long pointed outline and another shorter oblique outline. Neither offers a 1996 transition date. At Astoria the diagonal rows appear denser in 1951 than 1924. The Charlotte Street bend persists while roof patterns change. Eastern Parkway’s oval and adjoining crossing recur across exposures. No point registration or shadow calibration follows.

## Building dates and identity

| Source | Returned | Drawn records | Omitted | Missing height | Missing start |
|---|---:|---:|---:|---:|---:|
| Current | 86,247 | 86,193 | 54 | 48 | 827 |
| Retired | 4,504 | 4,502 | 2 | 1,752 | 1,263 |

Counts are window records and may repeat buildings. Missing-field counts refer to drawn records. Among retired records, 259 lack an end year, **349 have their start after their end** across 106 windows and 323 have equal year labels. QN0303 and QN0805 have 23 and 22 inversions respectively. Do not swap dates, infer continuous presence or treat a same-year interval as a precise exposure match. The agency ID is zero on 746 drawn retired rows. Use the layer, response digest and row ordinal for inspection. Repeated IDs within individual retired responses account for 618 excess occurrences.

## Replay offline

Use the same Pillow and WebP encoder versions for byte comparison. Supply the complete staging directory, private acquisition root with both logs, and the original city cache.

```sh
python scripts/qa_city_inputs.py /private/revisit/all /private/revisit /private/nyc-city /private/recheck.json
python -m pytest -q tests/test_city_inputs.py
```

The [report](../../research/citywide/frame-qa.json) contains no imagery. It records 1,890 original pixel digests keyed by window and layer year, with detailed diagnostics for 40 flagged views. No release, reconstruction acceptance or authorization to reuse these sources follows.
