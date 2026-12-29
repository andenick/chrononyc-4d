# Can another zoom level recover the missing aerial images?

**Keep all ten [priority windows](CITY_PRIORITY.md) open.** The seven empty windows yielded no visible coverage at any tested zoom. Some finer addresses returned HTTP 404, leaving coverage unknown. In the three partial windows, no previously empty original pixel had complete support at either finer level. No masks, image files in the atlas, placements or historical claims changed.

## Exact extent check

The [audit receipts](../../research/citywide/gap-audit.json) retain source URLs, service item IDs, SHA-256 digests, response sizes and per-level measurements. Coordinates are Web Mercator tiles in X/Y order. ArcGIS requests use level/Y/X. At level 16 the study window is 256 × 256 pixels. At levels 14 and 15 I cropped the corresponding 64 × 64 and 128 × 128 regions of the parent tiles. At 17 and 18 I assembled the complete 2 × 2 and 4 × 4 child grids. An opaque pixel contributes its geometric area inside the original window. I used no interpolated pixels for measurement.

### Empty windows

All seven are fully transparent at levels 14, 15 and 16. Each row below covers the full **65,536 original pixel areas**. A transparent result means the service returned images whose alpha values were zero. A 404 has no decoded mask. Neither result says what was on the ground.

| Area | Mosaic | Original X/Y | Level 17 | Level 18 |
|---|---|---|---|---|
| QN1402 | 1951 | 19333/24669 | 4 HTTP 404 | 16 HTTP 404 |
| QN1403 | 1951 | 19324/24672 | 4 HTTP 404 | 16 HTTP 404 |
| QN8492 | 1924 | 19308/24679 | Transparent | Transparent |
| QN8492 | 1951 | 19308/24679 | Transparent | 16 HTTP 404 |
| SI0301 | 1951 | 19275/24677 | Transparent | Transparent |
| SI9591 | 1996 | 19286/24672 | Transparent | 16 HTTP 404 |
| SI9593 | 1951 | 19273/24679 | Transparent | Transparent |

The exact crop matters. The 1951 parent of SI0301 has 29,488 visible pixels elsewhere in the tile and zero in the selected quadrant. The 1924 parent of QN8492 has 214 visible pixels, all outside the target.

### Partial windows, 1951

Each level column measures **opaque area overlapping the original gap**, expressed in original pixel areas. Overlaps from different levels cannot be added.

| Area | Original X/Y | Original gap | L14 | L15 | L17 | L18 |
|---|---|---:|---:|---:|---:|---:|
| BK1501 | 19303/24666 | 87 | 87 | 87 | 43.25 | 47.3125 |
| QN0302 | 19320/24628 | 512 | 512 | 0 | 0 | 0 |
| QN1491 | 19336/24666 | 37,027 | 104 | 215 | 79 | 66 |

I compared each five-level sheet with its rendered atlas window. In BK1501 a fine horizontal break crosses the upper roof rows and spans a longer stretch at finer levels. In QN0302 the seam to the right of the diagonal corridor vanishes in the coarse, blurred level 14 image. It remains visible at all other levels. In QN1491 a large rectangular void cuts through the pale band below the dark upper edge. A narrow strip still appears at right.

All finer overlaps touch an already visible cell in the original eight-neighbor grid. Level 18 covers only parts of 87 missing cells in BK1501 and 214 in QN1491. Coarser coverage can conceal breaks. These are related derivatives of one mosaic per year. Seek the independent dated frames and surveys listed in the priority register before tracing any continuation.

## Source and application checks

The 2026-12-29 UTC review used the [NYC OTI services](R1B_TILES.md) credited there under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The service metadata credits NYC OTI for 1924, NYS DOS for 1951 and NYC for 1996. The 1951 description identifies the Municipal Archives as an upstream supplier. Only the OTI mosaic endpoint was queried. ADR-019 remains disabled. The 1924 description itself references 1951, so verify original flight metadata independently. Years identify layers, not exact exposure dates. Keep the cropped and assembled study sheets private.

The audit covers 230 tile references including 10 cached originals. One level 14 parent is shared. Of 219 distinct additional addresses, 147 returned images and 72 returned HTTP 404. The service metadata requests are separate. The duplicate error body hash does not make the failing URLs interchangeable.

I inspected all ten screenshots in offline Chromium 156.0.8078.79 at a 390 × 844 touch viewport with both selectors on each affected year. The [tested bundle](../../research/citywide/qa-full.json) had SHA-256 `6e6aed66129d5fba3a4b78110f52dddc20279e79f178ef32051ea22223a99be2`. All seven missing slots displayed hatching and the correct year warning with no stale image. The three partial WebP alpha masks matched the original decoded masks byte for byte. No browser errors or external page requests occurred. This check covers mobile emulation only.

## Replay

Use the interpreter, original aerial cache and trusted HTML from [CITY_REPLAY.md](CITY_REPLAY.md). Set `GAPS` to an external, unsynced audit directory. The VM used `/tmp/codex-swift/nyc-revisit/gaps`. For a new cache, add `--fetch` on the first run to query only the pinned OTI services. The original ten tiles are always read locally.

```bash
"$PY" scripts/city_gap_audit.py "$TILES" "$GAPS" --atlas "$HTML" --sheets --browser
```

Omit the three optional checks for offline receipt verification alone. The script recomputes image and metadata digests. For unavailable addresses it checks saved HTTP status and error body digest receipts. Blue on private sheets marks transparency and brown marks missing responses. The `--candidate` switch writes a separate private JSON file instead of validating against the frozen report. Preserve and investigate any mismatch before revising the baseline.
