# New York in four aerial surveys

**Private research atlas • Five boroughs • R1 open**
Search a place, slide between two years and compare the interpretation with the source. Start from the [citywide research plan](CITYWIDE_HYPERPLAN.md), [priority checks](CITY_PRIORITY.md) or [replay instructions](CITY_REPLAY.md). These materials extend the four pilot areas with a citywide source reader. The existing 3D viewer and its approved geometry have not changed.

## Where to start

Open the downloaded ChronoNYC.html in a browser that runs local JavaScript. Everything needed for comparison is embedded. Opening a source or license link uses the network. A phone's file preview may disable scripting. The eight-page Field-guide.pdf and the searchable borough volumes work in ordinary PDF readers. Tap a photograph or map to see the source record and use PDF bookmarks to jump to a case. The Regional volume holds cross-city records.

In **Aerials**, choose a borough or tap the locator. Try the following comparisons. An aerial label identifies its source mosaic. Confirm the flight date before dating an event.

| Place | Look for | What could disprove an interpretation |
|---|---|---|
| Astoria Park · QN0191 | Compare the river edge in 1924 with the diagonal crossing and elongated enclosure in 1951. | Only 59.8% of the window lies inside the planning unit. Check shore plans and bridge shadows. This window does not show the 33rd Street corner. |
| Brownsville · BK1602 | Small roofs in 1924 give way to cross-shaped groups in open courts by 1951. | Test the footprint sequence against block plans and independent dated views before assigning a project or construction year. |
| Mott Haven–Port Morris · BX0101 | Compare continuous 1951 roof rows with the shorter groups in 1996. Follow the surviving streets. | Check tax maps and intervening imagery. The images cannot explain a cause. |
| Chelsea–Hudson Yards · MN0401 | Follow the fan of parallel lines in 1924 and 1996. Try to follow it again under the shadows in 2024. | Check plans for decks and underground alignments before inferring removal. |
| Freshkills Park North · SI0291 | A diagonal crossing spans a bend in both color views. | Check dated bridge plans and tide conditions. The unusually pale bank in 1951 needs independent confirmation. |

In **Archive**, clear any borough filter and search for a record ID. Try `ph-ny46` for the open roadway around the Union Square monument in an 1895 edition. Then inspect `mid-006` and `mid-007` for a January 1943 newsstand near Fourth Avenue and 14th Street. These framings cannot resolve the same camera or establish where the pedestal stood in 1943. In Astoria, `mod-23-2` shows the corner identified as 33rd Street and 31st Avenue in 2008. Look for the parapet diamonds above the awning. Nearby intersections need separate controls.

**All periods** links ten historical searches to the source reader. A date filter uses the leading four digits of a record date. Three records labeled “17th century”, “circa 1797” or “circa May 1960” remain in All dates. A publication or copy date can differ substantially from the time shown. The earliest period opens ten [history, landscape and stewardship references](CITY_LANDSCAPE.md). No photographic evidence is implied for dates before photography.

## How much was actually checked

- [262 local readings](../../research/citywide/) cover one roughly 460 m sample per NYC Planning 2020 NTA. Of 1,048 local aerial slots, 1,038 have full alpha coverage, three are partial and seven are empty. Six windows overlap their named unit by less than half of the tile. Count by borough field, including QN0151 in the Bronx.
- [98 wider positions](../../research/citywide/city.json) cover the zoom 13 index grid intersecting modern NYC units. Across four dates 221 have full alpha coverage, 168 are partial and three are empty. The two levels contain 1,430 nonempty images. They include overlapping views of the same underlying mosaics. The wider grid was checked for file integrity, masks and contrast, with no independent scene-by-scene historical sign-off.
- Automated screening compares 1,543 local pairs and 272 context pairs using correlation between two scales of grayscale detail. A low value can arise from shadows, mosaic alignment or scan quality. It can prioritize inspection. It cannot establish a demolition. The raw quality label `unchecked` means no basic automated defect was detected. Written visual readings are separate.
- [41 early maps and prints](CITY_EARLY.md), [8 early republic records](CITY_FEDERAL.md), [87 illustrated pages](CITY_PHOTOS.md), [23 mid-century records](CITY_MIDCENTURY.md) and [104 modern images](CITY_MODERN.md) have individual source readings and limits. There are 263 distinct file hashes, including 251 screen previews and 12 citation-only records. A photographic page can contain multiple views. Repeated negatives and derivative editions require another identity check. Regional and cross-boundary records may be absent from a single primary borough filter.
- The generated queue has 31,440 open research cells. A tile reference is attached only to the relevant date and image track. There are no accepted reconstruction cells from this pass.

## Checks and outstanding work

[First audit](CITY_INDEPENDENT.md) and [initial browser checks](../../research/citywide/first-qa.json) precede the later acquisitions. Review found ambiguous titles and dates, a clipped search field, a broken-image indicator on empty tiles and one disagreement between a planning code and the borough field. Repairs include explicit permissions, location-independent cache lookup, printed title checks, separate edition labels, exact six-digit NARA and Met searches, hidden empty images, and borough-based navigation.

The [final browser interaction report](../../research/citywide/qa-mobile-desktop.json) covers 38 screenshots in two emulated viewports. The [full reader audit](../../research/citywide/qa-full.json) tests every area, all 1,048 cyclic year pairs, 263 archive records, thumbnail withholding, date filters and borough membership. It decodes 2,082 image sides and separately checks 14 empty sides. Six decoded sides are partial. Both suites load the trusted HTML into offline Chromium. Physical phone access and live portal authorization remain untested here.

The next review needs independent controls and camera-matched 3D captures. Start with the [failed coverage and attribution cases](CITY_PRIORITY.md), then the four original pilots. Keep deployment held and all caches private. No round can close on these files alone.

## Recorded build

The citywide branch extends `81ef7fe`. Research passed 22 of 22. Wave 6 passed 5 schema and 11 finding checks. Policy v2.0 passed on all 279 tiles including 5 protected structures with zero violations. The active and total asset budgets remained 14.68 MB and 19.01 MB. TypeScript passed. The full suite passed 455 tests with one upstream AnyIO pytest deprecation warning. The checked-in HTML template is empty of source images. The two private atlas builds and CSV replays matched byte for byte.

The [mobile reading copies](../../research/citywide/qa-books.json) cover 525 separate pages across six volumes. Automated tests open each page, check text bounds, embedded image counts and source targets, and render a thumbnail to check for blank output. The eight-page sampler was also inspected visually. These are presentation checks. The separate 3D historical gate remains open.
