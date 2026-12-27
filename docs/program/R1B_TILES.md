# R1B private source review of the replacement windows

All **936 original z18 tiles** were recovered, hashed, decoded and rechecked offline. They total 23,728,768 bytes. The acquisition covers four expanded study areas and a separate two-tile window around BIN 3029669, retained for the [address investigation](R1_OUTLIERS.md). No release or historical registration was approved. No raster was added to the checkout.

Credit the NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), for the [1924](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer), [1951](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_1951/MapServer), [1996](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1996_Mosaic/MapServer) and [2024](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer) layers. The four years refer to source layers. Exact exposure dates remain unknown. Review montages were assembled and reduced for inspection only. The cache preserves original response bytes.

## Acquisition and identity

The [coverage file](../../research/r1/outliers/coverage.json) defines inclusive native tile bounds. The script selects exactly five entries and omits the old full Brooklyn rectangle. The distinction matters because the separate study lies outside the Brooklyn core.

| Window | Native tile grid | Tiles per epoch | Four-epoch bytes |
| --- | ---: | ---: | ---: |
| Charlotte Street | 8 × 8 | 64 | 6,301,894 |
| Eastern Parkway | 10 × 9 | 90 | 8,859,256 |
| Union Square | 6 × 7 | 42 | 4,451,862 |
| Astoria | 6 × 6 | 36 | 3,915,011 |
| BIN 3029669 | 2 × 1 | 2 | 200,745 |
| **Total** | | **234** | **23,728,768** |

Brooklyn was split into jobs of 54 and 45 tiles. Both use y 98595–98603, with x 77205–77210 and x 77210–77214. The nine shared tiles in column 77210 are read once per year. No individual job exceeds 64 positions. The first run reused 264 previously pinned Union Square and Astoria files and fetched 672 missing tiles. The replay verified 936 existing files with no network reads.

The [receipt](../../research/r1/second/tiles/receipts.json) records every URL, zoom, source CRS, year, XY index, relative path, SHA-256, byte length and luminance range. All original payload digests are distinct. Every image decodes to 256 × 256 pixels with full alpha coverage and varying luminance. The assembly date is separate from observation years. Prior OTI spot checks were verified wherever the same URL recurred.

Originals reside in `/workspace/scratch/r1b/tiles/{year}/{x}_{y}.tile`. The ArcGIS URL ends in `/tile/18/{y}/{x}`. Keep this reversal explicit. There is no Drive sync, deployment or automatic acceptance path.

## Visible conditions and exclusions

All 20 complete window-by-year mosaics were inspected north up at reduced size. [Manual review bands](../../research/r1/second/tiles/review.json) flag five visible opaque defects. The [diagnostics](../../research/r1/second/tiles/diagnostics.json) confirm the brightest scan-line position in successive 128-pixel strips, searching four pixels beyond each declared edge. This checks the chosen exclusions. It cannot discover every defect.

| 1924 native mosaic | Conservative exclusion, half-open | Measured peaks | Excluded source pixels |
| --- | --- | --- | ---: |
| Charlotte Street | x [1604,1615) | 1607–1611 | 22,528 |
| Eastern Parkway | y [1522,1532) and [1921,1939) | 1526–1529 and 1928–1935 | 71,680 |
| Union Square | y [482,505) and [891,919) | 484–500 and 896–904 | 78,336 |

The five bands exclude 172,544 native pixels in total. Coordinates start at the upper-left corner of the complete tile rectangle, before crop, resampling or reprojection. For each native window, add 256 times its minimum x and y tile indices to obtain global pixel-edge coordinates. Expand by the interpolation support before reprojection. The final visible mask count can differ after clipping. Preserve the unaltered source below the review overlay. Never infer a feature crossing a gap from nearby context alone.

- **BX.** The 1924 vertical streak cuts the eastern side. Indian Lake, the broad curved corridor and dense southern rows remain legible in the early images. By 1996 and 2024, smaller detached roofs occupy part of that area. The comparison cannot locate a specific former address.
- **BK.** The first 1924 line crosses the dark reservoir basin. The second traverses parkland farther south. The 1951 view shows changed grounds near the former basin. Modern orthos include the museum and extended Eastern Parkway frontage. Test foundation and terrain alignment separately from shadows and crowns.
- **MN.** One fine oblique line passes north of the park in 1924. A much wider white gap crosses the park. The 1951 view contains strong southern shadows, 1996 has dense canopy, and the 2024 image exposes more path texture. Seasonal visibility alone cannot establish historical removals.
- **QN.** The 1924 view contains open strips among blocks that appear densely lined in 1951 and later. Keep the strong diagonal corridor to the west distinct from 33rd Street. No comparable full-width scan gap was evident at review scale.
- **Separate site.** The arterial and diagonal corridor are visible through all four epochs. The 1951 image is soft. The angular reddish roof is easier to distinguish in 1996 and 2024. This evidence does not resolve the legal address, utility use or construction date.

## Verification

From a checkout with project dependencies, run the offline checks using

```bash
PYTHONPATH=src python -m pytest -q tests/test_r1b_tiles.py tests/test_r1b_windows.py
python scripts/r1b_tiles.py
```

The first command checks metadata, corruption handling and downstream window integration without a raster download. The second requires the private tile cache and recomputes all hashes, image checks and band diagnostics. To recover missing original bytes into the designated private cache, use `python scripts/r1b_tiles.py --fetch`. A changed cached tile or divergent pinned source stops the run. Review differences as a separate source version. Do not overwrite pins to hide a mismatch.
