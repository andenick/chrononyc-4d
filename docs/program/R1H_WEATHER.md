# R1H · Central Park weather in the 3D pilots

The two pilot scenes share one daily station. A station low, high or total describes a day in Central Park. It cannot establish conditions on a particular Brooklyn or Bronx street, let alone at a selected minute. Use the local solar clock to explore lighting and the dated station record for daily context. No new weather evidence applies to Queens, Union Square or the separate comparison app.

## From the source to the screen

I obtained one bounded public [GHCN-Daily station file](https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094728.csv.gz) for USW00094728. The 1,822,010 compressed bytes contained 466,077 station rows across all elements. SHA-256 was `410206b5c0e612dfd43665aee8211e0cac62b139d9d5badbd050e9d078444be1`. NOAA can revise that URL. The [source receipt](../../research/r1/eighth/weather/source.json) preserves the input and processed hashes, measurement and quality counts, exception dates, diagnostic rows and raw units. The raw CSV stays in private scratch. The station file is public NOAA data. The package's license field is inherited metadata.

Running the existing parser on that input reproduced all 57,693 packed days, including all seven fields for every day. The two checked-in compressed files are byte-identical. The rollup says it was generated on December 26, 2026 UTC. Daily keys run continuously from January 1, 1869 through December 16, 2026. This leaves 1856–1868 and December 17–31, 2026 outside coverage. All six preset dates agree with their calendar ordinals and packed weather fields. The source comparison does not independently verify the event titles, official clock times or visibility of a building.

| Element | Present | Missing | Quality flags | Special measurements |
| --- | ---: | ---: | --- | --- |
| TMAX, tenths °C | 57,686 | 7 | I × 34 | None |
| TMIN, tenths °C | 57,686 | 7 | I × 34 | None |
| PRCP, tenths mm | 57,693 | 0 | None | T × 4,927 |
| SNOW, mm of snowfall | 57,527 | 166 | I × 2, L × 8, W × 1 | T × 2,275 and P × 1 |
| SNWD, mm on ground | 41,132 | 16,561 | I × 4 | T × 1,205 and P × 1 |

The archive discarded quality and measurement flags. The viewer admits only the audited decoded payload, then applies the corresponding date exceptions in memory. A nonblank quality flag excludes that measurement. For temperatures the whole pair is withheld if either endpoint is missing or flagged. The temperature pair is absent on May 2–8, 1869. On October 5, 1894 and February 7, 1897 the reported low exceeds the high. In all, 74 ranges are withheld. The valid 17.8 mm of precipitation on May 2, 1869 remains visible. Estimated spring heat accumulates only qualifying pairs over 10 °C, resetting in January. A missing day can lower the resulting seasonal estimate. On missing dates the tree renderer uses neutral inputs. Autumn colors still use the calendar.

Only positive precipitation, snowfall and depth are displayed. T means trace, P means presumed zero. The pack cannot distinguish a trace from a zero. It also turns 731 missing depths into unmarked zeroes. No zero is shown as a measured dry day or bare ground. Legacy PRCP is a liquid-equivalent total that can include snow. In 2,133 raw packed rows, both snowfall and precipitation are positive. Possible wet pavement requires positive PRCP, a trusted low above freezing, zero packed snowfall with no missing or suspect flag, and no displayed snowpack. This visual cue can include days with trace snow. It gives no rain timing or surface observation. The corrected labels and tooltips describe summer on June 15, 1924, [public inspection of Central Library](R1H_PILOTS.md) on February 1, 1941 and precipitation on October 20, 1996. Limited library service began February 3. The 51 mm depth refers to Central Park.

The only pre-1912 depth measurement is 254 mm on March 12, 1888. March 13 adds 76 mm of snowfall to that anchor. The 330 mm depth displayed is explicitly an estimate. The packaged model uses prior depth plus snowfall, subtracting 18 mm per positive mean °C and half the day's precipitation on above-freezing days, clipped at zero. It resets in summer through September when snowfall is zero. This differs from the proposed decay and melt factors in WS17. The viewer suppresses uncertain positive estimates after a missing or flagged model input until a new depth anchor or modeled melt-out. Among 1,905 positive modeled depths, 330 are suppressed and 1,575 displayed as estimates. Of 2,641 positive station depths, three are suppressed and 2,638 retained. The February 1, 1941 reading of 51 mm is a retained station measurement. The coverage fraction on surfaces is a visual estimate, even then.

## Defect and decision log

| ID | Location | Failure | Evidence | Cause | Change | Retest | Remaining limit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H-W1 | Both pilots | False winter cold, steam and ice | December 17, 2026 showed −4 / 4 °C | Seasonal defaults | Missing fields stay null and dependent effects clear | Cold, missing, cold round trip | Calendar and ambient effects remain illustrative |
| H-W2 | Both pilots | Null or inverted temperatures | Seven May gaps plus two inverted pairs | Missing fields replaced and flags discarded | Withhold entire suspect range and exclude from growing degree days | 74 ranges masked | Unflagged endpoints can also be withheld |
| H-W3 | Both pilots | Daily total described as rain | 1888 mixed precipitation | PRCP treated as rainfall | Positive precipitation shown, wetness gated | 15,315 potential wet days | No measured surface moisture |
| H-W4 | Both pilots | Uncertain depth entered snow shading | January 23, 2001 flagged 127 mm | Input quality lost | Reject flagged depth and uncertain model chains | 3 positive station and 330 model values held | Melt model uncalibrated locally |
| H-W5 | Both pilots | Startup failed when station unavailable | Injected 503 and damaged gzip | Optional station in shared startup | Withhold unverified data and presets, retain clock | Recovery with same decoded payload | HTTPS or localhost needed for Web Crypto |
| H-W6 | Brooklyn | Event labels exceeded evidence | 1924, 1941 and 1996 tooltips | Legacy preset text | Qualify all three in memory | Preset labels and inspection tooltip checked | No reservoir geometry inference |
| H-W7 | Bronx | Same 20:35 readout with different blackout states | ArrowLeft then ArrowRight | Range input decimal precision | Round to minutes at input and comparison | See clock replay below | Civil midnight ends the illustration only |

## Engine replay

The [first replay](../../research/r1/eighth/weather/red.json) failed 10 of 11 checks, then HTTP 503 rejected startup. The [extended replay](../../research/r1/eighth/weather/replay.json) passed 21 checks including all dates, the independent precipitation value on a partial date, a suspect upstream depth seed, two reversion sequences and four damaged or unavailable loads. It uses the TypeScript engine, real THREE geometry and a simulated fetch without browser rendering. A truncated gzip, another station, a one-field change or HTTP error withholds the weather and six station-backed presets. The app can still open. Replacing the input and reloading restores the original state. The digest is over decoded bytes so a host that transparently expands gzip gets the same check. A future source release requires another audit and matching mask and digest update. No raw source, checked-in rollup, tile, database or public deployment changed.

## Clock replay

[The first Chromium run](../../research/r1/eighth/weather/clock-red.json) exposed a boundary discrepancy that the direct event test missed. The preset put the clock at 20:35 local solar time. One ArrowLeft and one ArrowRight returned it to the same display and solar position but without the blackout. The browser serialized the range value as 20.5833333333333, slightly below 1235/60. The revised clock compares integer minutes.

| Moment | Archived local time | Pilot solar time | Solar azimuth | Elevation |
| --- | --- | --- | ---: | ---: |
| March 13, 1888 | 09:00 EST | 08:55 | 123.9° | 29.6° |
| June 15, 1924 | 14:00 EDT | 13:04 | 222.6° | 68.1° |
| February 1, 1941 | 12:00 EST | 11:50 | 177.2° | 32.2° |
| July 13, 1977 | 21:36 EDT | 20:35 | 312.3° | −11.4° |
| October 5, 1977 | 11:30 EDT | 10:46 | 155.1° | 41.3° |
| October 20, 1996 | 15:30 EDT | 14:49 | 227.1° | 25.5° |

These readings test the running viewer. Independent shadow validation remains open. At the Bronx site the model switches off window lighting for the blackout illustration at 20:35 apparent solar time and the illustration ends at 22:59, the converted civil midnight. The day label follows the selected station date when the solar slider is moved. The UI does not provide UTC observations at those instants.

[The revised Chromium run](../../research/r1/eighth/weather/clock.json) passed 20 captures at 1280 × 850 using one offline Chromium 156 instance with SwiftShader. The six preset clocks matched, the displayed solar azimuth and elevation changed, and the sun readout reported direct light off below the horizon. February 29, 2024 is day 60. Moving from December 31, 2024 to 2025 correctly reduced day 366 to 365. December 16, 2026 retained 2.8 mm of precipitation, December 17 showed no weather and May 2, 1869 withheld only the temperature range. An altered station file returned with HTTP 200 removed the station-backed buttons and observations. The day/night clock still changed. Reloading the intact file restored the six controls, daily data and original sun reading. No console, page or external-request errors were recorded.

I checked all 20 screenshot hashes and inspected both contact sheets. In the [rendered foreground check](../../research/r1/eighth/weather/pixels.json), the same 230 × 270 pixel region around the Bronx foreground building matched exactly on preset entry, after the one-minute keyboard reversal and at 22:58. Both 20:34 and 22:59 differed from the onset by more than four levels on at least one RGB channel in 17,122 pixels. Both had 113 warm pixels (red above 120 and above 1.2 × blue) versus zero in the blackout frames. That measures a reversible rendered change. It cannot establish which apartments had power.

The screenshots show mismatches between scene date and independently selected orthophoto. The March 1888 view uses a 1924 image and had no visible building tiles. Moving the year slider to 1856 after the 1996 preset retained the 1996 image. Do not read contemporary buildings or streets from these backgrounds into the selected year. A visible orthophoto date beside the scene date would help. The test covers desktop Chromium and tested camera frames only. The tile HUD updates asynchronously and these samples are unsuitable as steady-state draw budgets.

## Repeat privately

Run in the checkout with viewer dependencies installed, the Python environment active and a fresh output folder outside the build and repository. `RAW` points to the exact station CSV.gz described above. `FULL` is the full R1H pilot build. The Node harness uses the installed TypeScript transpiler and THREE. Its CommonJS test loader triggers a THREE deprecation notice under Node 24. This does not occur in the viewer.

```sh
PYTHONPATH=src python scripts/qa_r1h_weather.py "$RAW" > "$SCRATCH/source.json"
cmp research/r1/eighth/weather/source.json "$SCRATCH/source.json"
node scripts/qa_r1h_weather.cjs > "$SCRATCH/replay.json"
PYTHONPATH=src python -m pytest -q tests/test_r1h_weather.py
python scripts/qa_r1h_weather_browser.py "$FULL" "$SCRATCH/pilot-clock"
python scripts/qa_r1h_weather_browser.py "$FULL" "$SCRATCH/pilot-clock" --verify-only
```

Three weather tests passed. Browser QA used the local build and injected local responses only. The compact comparison package does not run this engine. Keep screenshots private and publication on hold.

## Independent inspection of the v2 daylight comparison

This review covers **R1H v2** of the separate private `Light.html` viewer for Charlotte Street, before the subsequent warning and outline comparison. The [v2 numeric receipt](../../research/r1/eighth/weather/charlotte-light-v2.json) pins that HTML, the frame manifest, the embedded school mesh and the daily source. I inspected all 97 WebGL frames in contact sheets, verified their hashes, checked the three phone layouts, opening screen and paused screen, and reopened frames 036, 065, 093 and 094 at native resolution.

The 15 station values below match the raw records. These fields have blank quality and measurement flags on the three dates. Each station image matched its expected control exactly at 09:00, 12:00, 17:00 and 22:00 solar time. In all 12 sets the missing image exactly matched the dry control and repeated dry image. These are neutral rendering defaults. A missing record does not establish dry pavement.

| 2026 date | Central Park range °C | PRCP mm | Snowfall mm | Ground depth mm | Matching control | Noon pixels differing from dry |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| January 15 | −4.4 to 8.3 | 0 | 0 | 0 | Neutral, same as dry | 0 |
| July 15 | 23.9 to 35 | 6.9 | 0 | 0 | Wet | 349,631 |
| February 25 | −3.3 to 6.7 | 2.3 | 36 | 279 | Snow | 385,105 |

I counted RGB differences over four levels on any channel of the 900 × 560 buffer. The snow simulation replaces the exposed aerial with uniform ground shading. Roads, markings and the original roof photo disappear. The 279 mm depth is for Central Park. The survey's report of snow at the school does not supply a depth or clearance map. July wetness persisting across four hours is a comparison setting, with no evidence of continuous rainfall.

The scene admits 726 tree estimates. None of their trunk centers fell inside the pilot school polygon. There are 58 frames with bare trunks, 31 with crowns, and eight with the layer off. The count covers the scene pool and does not indicate the number visible from any camera. Bare trunks look like poles and lack branches. The forced snow test removes most photographic color. At noon the January and February controls had zero pixels where G > 50, G > 1.15 × B and G > 1.2 × R. July had 27,967. This confirms the seasonal display switch only. The comparison uses a July canopy switch, distinct from the pilot heat model. The controls cannot establish 2026 survival or the true extent of shade.

**Geometry finding.** The v2 2024 aerial in 093 shows a wider, rotated roof with a continuous northern span. The orange plan in 094 has a central northern recess and different wings. In 036 the exposed photographic roof protrudes around the clay model. In 065 the snow simulation conceals this discrepancy. The same discrepancy is measurable without fitting any photograph. For BIN 2009865 the script verifies the GLB has an identity node, reads the indexed triangles, projects them to local east and north using `(x, −z)`, discards zero-area projections and takes the polygon union. The projected envelope covers 1,102.24 m². The pilot dossier outline covers 1,523.97 m². They share 772.08 m², yielding **0.4164 intersection over union**. Discrete Hausdorff distance is 8.64 m. Roof overhangs and massing can differ from a footprint. The exact historical walls and their shadows remain unresolved. Preserve both hypotheses for comparison and disclose the conflict.

To reproduce against the archived v2 inputs, set `V2` to the private directory containing `v2.html`, `light.json`, `observations.json` and `frames/charlotte_st/`. The [script](../../scripts/qa_r1h_weather_light.py) deliberately checks the v2 hashes and reads existing images without starting a browser.

```sh
python scripts/qa_r1h_weather_light.py "$V2" "$RAW" > "$SCRATCH/charlotte-light-v2.json"
cmp research/r1/eighth/weather/charlotte-light-v2.json "$SCRATCH/charlotte-light-v2.json"
```
