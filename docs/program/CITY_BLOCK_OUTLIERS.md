# Three windows where a 1920 start dominates the early model

**Open R1 · Private comparison · 29 December 2026 UTC**

The largest change occurs in Queens Village. Removing records dated 1920 leaves three of the 670 raised shapes in 1924. It strips away rows over open-looking ground **and** rows over regularly spaced dark marks. In 1951 the same filter removes many shapes over visible roof bands. A blanket exclusion would lose useful comparisons. Keep the date test reversible and investigate contrasting parcels within each group.

I inspected six five-panel strips in the full Block reader. Each strip shows the aerial, its central 2× enlargement, dated plan, dated orbit and orbit without records reporting 1920. **1920 / plan** counts outlines. **Raised** counts volumes before and after omission. **Pixels** uses the same [pre-compression RGB test](CITY_BLOCK_CHALLENGE_OTHER.md) at 268 × 268. The last column identifies the JPEG by a SHA-256 prefix. The mosaic years link to the source tiles. I used the embedded previews offline.

| Site and mosaic | 1920 / plan | Raised | Pixels | JPEG SHA-256 prefix |
|---|---:|---:|---:|---|
| QN1303 · [1924](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer/tile/16/24638/19343) | 668 / 671 | 670 → 3 | 6818 | `5d841e93236a16ec` |
| QN1303 · [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer/tile/16/24638/19343) | 668 / 1023 | 1022 → 355 | 6437 | `9d3fc09e51675699` |
| BK1702 · [1924](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer/tile/16/24657/19307) | 484 / 528 | 528 → 44 | 5508 | `18d35111a0f41351` |
| BK1702 · [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer/tile/16/24657/19307) | 484 / 1040 | 1040 → 556 | 5558 | `0f66cbad6540a217` |
| BX0902 · [1924](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer/tile/16/24614/19321) | 140 / 146 | 146 → 6 | 2409 | `d53a3613d22d40cf` |
| BX0902 · [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer/tile/16/24614/19321) | 140 / 243 | 243 → 103 | 2307 | `12be5b63334bca1b` |

The [frame register](../../research/citywide/frame-sources.json) records the bounds, current and retired footprint queries and response hashes. The 1924 and 1951 aerials credit NYC OTI and NYS DOS respectively under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are standard zoom 16 windows, each roughly 463 m across. The reader uses a 256 × 256 preview, or about 1.8 m per source pixel. Enlarging it adds no independent detail. A dark patch may be a shadow or tree. Exact exposure dates remain unknown.

## What to challenge

The following pixel pairs locate **model centroids** in the 268 × 268 full plan panel, measured right and down from its upper left. They are starting points for a second reviewer. Individual roof matches remain unresolved.

### QN1303 · Queens Village

- **1924.** A pale diagonal separates darker northern patches from several regular southern ranks. The 2× image shows the transition. The model repeats long green strips over both. Omission exposes the northern patchwork and parallel dark marks in the south. Three shapes remain around the more open ground.
- **1951.** The street bend separates two row angles. Roof bands extend along both. The test leaves scattered groups north of the bend while clearing most southern masses, although southern rows are still legible in plan.
- **Test.** Compare BIN 4227062 at (184, 33) with BIN 4226561 at (105, 198). Anchor an early lot map on the bend and an independent crossing. Look for evidence of each primary roof and its rear structures before using a shared year. DOITT 920027, BIN 4502932, lacks a usable height in these vectors. That explains why 668 suppressed outlines remove only 667 volumes.

### BK1702 · East Flatbush-Farragut

- **1924.** A bright transverse street passes below a short alternating light and dark row. Several longer raised rows continue north into much less distinct ground. Removing 1920 clears both the conspicuous street row and the uncertain northern ranks. An orange angled mass still stands below the crossing to the right.
- **1951.** Dense parallel strips now appear on both sides of the street. Removing the same records cuts gaps through the north and a narrow southern group. Roof marks remain visible in the gaps.
- **Test.** Compare BIN 3111834 at (181, 49) with BIN 3111751 at (149, 96) beside the transverse street. Check the north and south frontages on separate dated plates. The orange mass at (211, 153) is a useful control. Retired DOITT 488301, BIN 3112625, reports a 1914 start, so its survival tests selection logic only.

### BX0902 · Soundview-Clason Point

- **1924.** A bright vertical stripe runs through the western group. The central enlargement misses it. East of the diagonal, a row rises over rectangular changes of tone with few clear roof breaks. Both outer groups nearly vanish when 1920 is omitted. The crossing and a small central cluster are still legible.
- **1951.** Parallel roof runs now appear on the east. Omission exposes one run while leaving a neighboring row raised. The earlier white stripe is absent. Visibility here cannot establish when the western structures appeared.
- **Test.** Compare BIN 2022187 at (201, 122) near the eastern rectangles with BIN 2022130 at (106, 102) near the wedge. Use an overlapping 1920s exposure for the western edge. The final reader flags this stripe in 1924. The warning does not recover the covered ground.

**Extent of the bright stripe.** The [reader check](../../scripts/city_block_lines.py) counts pixels where both Pillow grayscale and opacity reach 245 on an 8-bit scale. In the embedded 1924 WebP, zero-based columns 25 through 29 have respectively 256, 256, 256, 253 and 213 qualifying pixels out of 256. Only these five columns meet the 75% threshold. Intersect each reported 1920 footprint with the full-height strip from x = 25 to x = 30 in source coordinates. Nineteen have positive overlap. Seven overlap by at least half their area. Two, DOITT 1158185 and 1157511, fall entirely inside the strip. This is a screening mask. The origin of the line and actual loss beneath it are unresolved.

## What the counts represent

I decoded each window’s compressed vectors in the pinned reader and applied [the dated filter](../../scripts/city_blocks.py). The sets of 1920 records, compared by DOITT ID and retired flag, are identical between dates at each site. Each set has as many distinct BINs as records. Several BINs can share a parcel. Their reported starts may derive from a common source.

| Window | Retired records in group | Touch frame edge | Small low footprints away from edge |
|---|---:|---:|---:|
| QN1303 | 1 | 52 | 231 |
| BK1702 | 5 | 16 | 158 |
| BX0902 | 2 | 12 | 11 |

The last column is a screen for records needing separate checks from the main frontage. I counted records with no edge flag, a positive height below 4.5 m and clipped area below 35 m². These thresholds do not identify uses. To reproduce, decode each `vectors` payload from base64 and gzip, join the polygon parts of each record using their holes, and scale coordinates by `width_m / 10000` for approximate metres or by `256 / 10000` for the stripe mask. The [vector builder](../../scripts/city_model.py) defines the row format.

## Soundview alert verified

The initial build `2ae3438c3fd8` showed no warning at BX0902 in 1924. The final build `ca339a233af0` displays **Bright scan lines · verify source**. The other five aerial views in this check still have an empty warning. The alert sits over the image in the reader interface. The five-panel JPEGs record the canvases only.

I also tested the omission link in a 390 × 844 touch viewport in Chromium. The 1924 view showed the full alert along the bottom of the tilted scene, with six volumes left. Tapping 1951 cleared the alert and left 103 volumes. Neither date introduced horizontal page overflow. This was browser emulation.

All six JPEG files matched byte for byte across the two builds. The only differences between the two JSON receipts were the HTML digest and that single warning. The embedded aerial hashes, counts, camera comparisons and membership checks stayed fixed. The alert closes a display gap. The feature dates and the source of the stripe remain unresolved.

| Private run folder | Reader HTML SHA-256 | Report SHA-256 |
|---|---|---|
| `outliers/` | `2ae3438c3fd85bacbbc8082c8c2f0f57ccba397aa8b16c7984517a1757ac75dc` | `690eac7fe1f8d1d7fe45719ea6c22a9528c2556bac8dc14a923017402203ac8a` |
| `outliers-final/` | `ca339a233af0c35e8a5db9bd217293bec2ccc647099f0af3b2f3be1a241e509c` | `54a92ecee1daf83f398f2e25dcefda7792362ec5c7259fb85a94704a6253f3cb` |

## Replay

Open the full private `ChronoNYC-Blocks.html` from the final build. Append `#BX0902/1924/orbit/dated/omit/1920`. Restore all starts before switching to the dated plan and aerial. Check the warning in 1924, then switch to 1951 and check that it clears. Substitute the other codes and mosaic years from the table. These areas are outside the twenty curated close-ups. They have a centered zoom and no dedicated close-up note.

The [final receipt](../../research/citywide/block-outliers.json) matches `outliers-final/report.json` beside the six JPEGs. It includes the original image hashes, embedded WebP hashes, links, warning text, replay fragments and membership checks. Chromium 156.0.8078.79 logged zero page or console errors and no external page requests. To replay the six digest and warning checks set `RUN` to the directory containing `release/` with the final HTML and its adjacent JSON. Run from the repository root in the project environment. Browser and graphics versions can affect image hashes.

```bash
PYTHONPATH=scripts python - "$RUN/release/ChronoNYC-Blocks.html" <<'PY'
import sys, shutil
from pathlib import Path
from base64 import b64decode
from playwright.sync_api import sync_playwright
from qa_city_blocks import CAPTURE, N, serve
from city_frames import digest, read

html = Path(sys.argv[1])
raw = html.read_bytes()
proof = read(html.with_suffix('.json'))
assert digest(raw) == proof['html'] == 'ca339a233af0c35e8a5db9bd217293bec2ccc647099f0af3b2f3be1a241e509c'
capture = (CAPTURE
    .replace("const note=$('blockText').textContent", "const note=null")
    .replace("$('detailNote').hidden===false&&note.length", "$('detailNote').hidden&&$('focusBlock').hidden")
    .replace("click('focusBlock')", "")
    .replace("panel(3)", """$('startYear').value='1920'
      $('startYear').dispatchEvent(new Event('change'))
      need(d.start==='1920','year selection')
      panel(3)"""))
http = serve(raw)
url = f'http://127.0.0.1:{http.server_port}/'
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=[
            '--disable-accelerated-2d-canvas', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        page = browser.new_page(viewport=dict(width=1360, height=980), service_workers='block')
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        page.goto(url, timeout=80000)
        page.wait_for_selector('#stage[data-ready=yes]')
        for k in ('QN1303', 'BK1702', 'BX0902'):
            rows = {y: proof['checks'][k][y] for y in ('1924', '1951')}
            for r in page.evaluate(capture, dict(code=k, rows=rows, size=N)):
                line = k == 'BX0902' and r['year'] == '1924'
                assert r['warning'] == ('Bright scan lines · verify source' if line else '')
                print(r['replay'], r['group'], r['volumes']-r['lifted'], digest(b64decode(r['jpg'])), r['warning'])
        browser.close()
finally:
    http.shutdown()
PY
```
