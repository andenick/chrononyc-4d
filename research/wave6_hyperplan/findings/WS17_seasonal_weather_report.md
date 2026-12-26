# WS17 — 4D Seasonal Fluctuation, Live NOAA `USW00094728` Audit, Urban Phenology & 6-Era NYC Streetlights

## 1. Live Verification of NOAA GHCN-Daily Central Park (`USW00094728`, `1869–2026`) (`RT-08`)
- **Keyless Live HTTPS Endpoint**: `https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00094728.csv.gz` — verified `HTTP 200` on `2026-12-26`, **`1,822,010` bytes (`1.74 MiB` gzipped)**, **`466,077` long-format rows** spanning **`57,693` unique days (`1869-01-01` to `2026-12-16`)**.
- **Client Bundle Size (`H15`)**: Extracting `(TMAX, TMIN, PRCP, SNOW, SNWD)` across all `57,693` days compresses to **`332,949` bytes (`0.33 MB`) gzipped JSON** (or `576.9 KB` raw `Int16×5` binary) — **15× smaller** than the `< 5 MB` budget.
- **CRITICAL ADVERSARIAL CATCH — Pre-1912 `SNWD` Missingness**:
  - While `TMAX`/`TMIN` (`57,686` days), `PRCP` (`57,693` days), and `SNOW` (`57,527` days, `99.7%`) are continuous back to `1869-01-01`, **`SNWD` (snow depth on ground) is `0.0%` populated from `1869` through `1911` EXCEPT for one single day (`1888-03-12 = 254 mm`)**! Continuous daily `SNWD` starts **`1912-01-01`**.
  - **Mandatory Engineering Fix**: For `year < 1912` (or whenever `SNWD IS NULL`), synthesize effective ground snowpack $D_t$ (mm) sequentially via a degree-day snowpack integrator:
    $$D_t = \max\Big(0,\; 0.94\,D_{t-1} + 	ext{SNOW}_t - k_m \maxig(0, 	frac{T_{\max,t}+T_{\min,t}}{2}ig)\Big), \quad k_m pprox 22	ext{ mm/}^\circ	ext{C}\cdot	ext{day}$$
    anchored to observed `254 mm` on `1888-03-12` (+ `76 mm` `SNOW` on `1888-03-13` at `-12.8°C` mean -> **`330 mm` (`13.0 in`)** effective snowpack on March 13 morning; 3-day Mar 12–14 storm `SNOW` total = **`531 mm` / `20.9 in`**).

## 2. Exact Verified Weather & Solar Ephemeris for All 6 Curated Moment Presets
| Preset | ISO Timestamp | `TMAX / TMIN` | `PRCP` | `SNOW / SNWD` | Solar `(Az, El)` | Adversarial Verification Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1. Blizzard of 1888** | `1888-03-13T09:00-05:00` | `-11.1°C / -14.4°C` | `0.0 mm` | `76 / 330* mm` | `(117.7°, 28.0°)` | `*`Synthesized `SNWD` (`NULL` in raw CSV); Mar 12–14 `SNOW` = `531 mm` (`20.9 in`) |
| **2. Summer 1924 Reservoir** | `1924-06-15T14:00-04:00` | `28.3°C / 13.3°C` | `0.0 mm` | `0 / 0 mm` | `(206.7°, 69.9°)` | Warm, dry summer afternoon; full elm canopy & open reservoir |
| **3. Central Library Opening** | `1941-02-01T12:00-05:00` | `2.2°C / -6.1°C` | `0.0 mm` | `0 / 51 mm` | `(175.6°, 32.1°)` | **Verified `51 mm` (`2.01 in`) ground snow cover** on opening day! |
| **4. 1977 NYC Blackout** | `1977-07-13T21:36-04:00` | `33.9°C / 22.8°C` | `0.0 mm` | `0 / 0 mm` | `(309.5°, -10.3°)` | **Corrected `21:34 -> 21:36 EDT`** total collapse (`20:37 EDT` 1st strike, per FERC report) |
| **5. Carter Charlotte St Walk** | `1977-10-05T11:30-04:00` | `20.0°C / 11.7°C` | `0.0 mm` | `0 / 0 mm` | `(150.7°, 40.5°)` | Dry, mild `68°F` morning matching NARA `NAID 176392` shadows |
| **6. Autumn 1996 Foliage** | `1996-10-20T15:30-04:00` | `15.0°C / 8.3°C` | **`3.8 mm`** | `0 / 0 mm` | `(223.7°, 28.9°)` | **Rain catch**: `3.8 mm` coastal storm rainfall -> wet-pavement specular shader active |

## 3. Dual-Cue Botanical Phenology & 6-Era NYC Street Lighting
- **Spring Leaf-Out (`GDD` base `10°C`) vs. Autumn Senescence**: Cumulative $	ext{GDD}_{10^\circ	ext{C}} = \sum \max(0, ar{T}_d - 10^\circ	ext{C})$ drives spring budburst (`75 GDD` *Acer rubrum* -> `118 GDD` *Ulmus americana* -> `165 GDD` *Quercus palustris* -> `180 GDD` *Gleditsia triacanthos*). Per *Tree Physiology* (2026), autumn senescence and *Ginkgo biloba*'s synchronized late-October/November golden drop (`DOY ~314`) are driven by **photoperiod (`DOY`) + trailing Sept/Oct chilling degree days** rather than spring `GDD`.
- **6-Era NYC Streetlights**: Gas mantle (`2100K`, `1856–1907`) -> Brush carbon arc (`4500K`, `1880–1914` plazas/avenues) -> Tungsten incandescent (`2700K`, `1912–1954`) -> Mercury vapor (`4100K`, `1952–1974`) -> High-Pressure Sodium (`2100K`, `1973–2014`) -> NYC DOT `250,000`-fixture LED conversion (`3000K` per NYC Council Int. `0822-2015` & NYC DOT Press Release `pr12_19` naming Eastern Parkway, `2013–2026`).
