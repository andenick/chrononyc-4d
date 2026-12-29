# Verify the 2010–2022 aerial inputs

The [offline audit](../../research/citywide/phase-qa.json) independently reconstructed **112 windows by date** from [462 distinct NYC tiles](../../research/citywide/phase-sources.json). All 112 RGBA hashes and encoded WebP previews matched. Sixteen windows at seven dates required 483 tile references because some overlap. These checks establish correspondence to cached inputs. Historical approval and public export remain withheld.

## What to exclude

I visually screened the 112 reduced images with missing pixels marked magenta. **Swinburne Island (SI9591-2)** has a southern gap on all seven dates. Exclude rows 312–319 of each 320 px image when comparing dates. The last six rows are entirely transparent. The two above them include transition pixels. In 2016 also exclude columns 142–143 at rows 181–182. One transparent pixel at x 32, y 30 in [the source tile](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2016/MapServer/tile/17/49351/38575) affects four resampled pixels. Coordinates start at zero, upper left.

The other 105 frames are opaque. No complete near-white or near-black stripe appeared. The largest near-white fraction is 1.25% at JFK in 2016, where the bright terminal remains legible. The dark diagonal in the water east of Hoffman Island in 2012 and variations in water tone around both islands deserve caution. Avoid inferring shore migration from these contrasts. At Union Square, foliage in the earlier summer frames obscures paths visible in the later views. At Fort Hamilton, the southern roof arc is visible throughout these new views. This does not resolve [the earlier date conflict](CITY_DOUBLEDAY.md).

## Dates, credit and reuse

The audit checks item and service identities, source descriptions, credits and the [NYC terms link](https://www.nyc.gov/home/terms-of-use.page). The 2010–18 items credit the New York State Orthoimagery Program. In 2020 the description supplies the program name because the credit field is empty. The 2022 item credits NYC OTI. Only its service enables the tile export API. This setting conveys no project release approval.

| Edition | Capture information in the item description |
|---|---|
| 2010 | April 1–10 outside Manhattan. June 15 in Manhattan. |
| 2012 | March 30–April 6 outside Manhattan. June 15–16 and 20 in Manhattan. |
| 2014 | April 1–3 outside Manhattan. April 25 for water. June 1 in Manhattan. |
| 2016 | March 26–April 5. |
| 2018 | April 14–May 2. |
| 2020 and 2022 | Edition labels only. No frame dates supplied. |

The first two services describe selective true orthorectification outside Manhattan for buildings over six stories. Avoid matching individual roof edges without separate registration controls.

## Offline replay

Use the [Field environment](CITY_FIELD_REPLAY.md). The private input directory must include `itemYEAR.json`, `serviceYEAR.json`, the URL-hashed files under `tiles/`, `phase-sources.json` and `photos.json`. Use a fresh unsynced output directory outside the checkout. Omit `--sheets` for a numeric check only.

```bash
set -euo pipefail
umask 077
PY=/workspace/chrononyc-4d/.venv/bin/python
SOURCE=/tmp/codex-swift/nyc-phases
OUT="$(mktemp -d "${TMPDIR:-/tmp}/phase-audit.XXXXXXXX")"
PYTHONDONTWRITEBYTECODE=1 "$PY" scripts/qa_city_phase_inputs.py "$SOURCE" "$OUT/check.json" --sheets "$OUT/sheets"
cmp "$OUT/check.json" research/citywide/phase-qa.json
```

The [checker](../../scripts/qa_city_phase_inputs.py) derives Web Mercator pixel edges from the prior geographic bounds. It compares them with the integer source grid and enumerates the actual sample rows and columns. The 56 zoom-16 frames stay on their original grid. The 56 zoom-17 frames use the same ground window as their zoom-18 predecessors. Seven sites require half-pixel offsets across 49 frames. Astoria shifts in x, Eastern Parkway in y, Charlotte Street and all four islands in both. Union Square needs neither. Explicit neighbor averaging in premultiplied alpha reproduces these shifts. Decoded alpha matched exactly. The highest mean absolute RGB difference over visible pixels from lossy WebP was 4.47 out of 255 in Astoria, 2016.
