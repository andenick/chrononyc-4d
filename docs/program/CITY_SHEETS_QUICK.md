# Five boroughs on a phone

**Private study · 29 December 2026 · One window per borough**

Open `Five-boroughs.html` in a browser with WebGL 2. A phone’s file preview may show a blank page if it disables scripts. On a device with Python 3, run the offline launcher from the repository root. Set `R` to the absolute path of the private release directory outside the checkout.

```sh
python scripts/serve_phase_reader.py --five "$R/Five-boroughs.html"
```

The launcher checks the file against the [review receipt](../../research/citywide/sheets-quick.json). Open the printed address on **that same device**. It cannot connect a phone to a server running elsewhere. Press Ctrl+C to stop.

## Explore

1. Start in Union Square in 1951. Drag to orbit, pinch to zoom and tap a roof for its record. **Fit** resets the view.
2. Use the place menu or arrows to move between boroughs. Choose a year, then compare **Aerial**, **Outlines** and **3D**. Use **Hide year** to test how much depends on one reported start date. Choose **All** to restore the candidates.
3. Open **1950 map**. Read the limits below the image, scrolling in landscape. **Compare 1951 aerial** returns to the same location. Scale and orientation differ. Some map copies postdate 1950.

## What to look for

The numbers count raised model candidates under the dated filter. They cannot establish historical building counts.

| Window | 1924 | 1951 | 1996 | 2024 | Evidence gap |
|---|---:|---:|---:|---:|---|
| Union Square | 97 | 113 | 131 | 137 | A bright scan line crosses the 1924 park. The mapped triangle cannot date the adjacent roof. |
| Astoria, 33rd Street at 31st Avenue | 212 | 452 | 485 | 506 | Repeated roof rows and hatched census blocks cannot settle lot boundaries. |
| Charlotte Street | 6 | 16 | 119 | 123 | The 1951 curve has many more roof marks than raised forms. The map fit cannot locate individual walls. |
| Eastern Parkway | 49 | 67 | 68 | 70 | A broad cap hides pale curves by the library. The Arch height remains unresolved. |
| Sailors’ Snug Harbor | 38 | 197 | 205 | 209 | A map fold crosses the label. The street edge cannot verify interior paths. |

See the [Manhattan and Queens notes](CITY_SHEETS_NORTH.md) and [independent southern review](CITY_SHEETS_REVIEW_SOUTH.md).

## Reproduce the checks

Keep the companion `Five-boroughs.json` beside the HTML. With Playwright and Chromium installed, run the [touch replay](../../scripts/qa_sheet_quick.py).

```sh
python scripts/qa_sheet_quick.py "$R/Five-boroughs.html" "$R/quick-checks"
```

Chromium touch emulation at 390 × 844 and 844 × 390 passed 40 orbit views, five portrait roof selections, ten rotations and resets, ten map comparisons and two fresh loads of `#charlotte_st/1996/orbit/dated`. No browser errors or horizontal overflow appeared. The output includes 50 screenshots and their hashes in `report.json`. Physical phone access and historical accuracy remain unverified.
