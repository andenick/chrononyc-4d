# R1K · Which crossings can we recognize in the old aerials?

**Neither pilot has enough independent ground evidence to align the imagery.** I looked for paths, street axes and paved surfaces on the full R1J review mosaics. Of 32 searches, 30 produced modern reference positions. I could mark plausible older counterparts in 68 of 90 comparisons. Even 1996 against 2024 gives more than 5 m RMS separation in both areas. Several locations clearly changed. These observations cannot separate physical changes, reading error, different road conventions and image error.

[Search design](../../research/r1/eleventh/pilots/plan.json) · [All candidate coordinates and cautions](../../research/r1/eleventh/pilots/points.json) · [Individual vectors and quadrant results](../../research/r1/eleventh/pilots/result.json) · [Source metadata and masks](../../research/r1/eleventh/pilots/sources.json)

## How I picked the marks

The [R1B source ledger](../../research/r1/second/tiles/receipts.json) and R1J private review package supply the unregistered eight RGB WebP images. Initial screening used 2024 image overviews with 100 px graticules and 24 px exclusion circles around the earlier 16 curb references and ten [R1F DCP checks](R1F_PILOTS.md) per area. Original addresses, roofs, shadows, and models never supplied ground coordinates. Some roads and imagery are shared with previous challenges. Minimum distances to the nearest earlier control among retained modern readings were 39.33 m in the Bronx and 33.25 m in Brooklyn. No independence or blind designation follows.

1. Before reading the first enlarged panels I specified [24 searches](../../research/r1/eleventh/pilots/grids.json) with date-specific random offsets. Each unmarked excerpt spans 160 original pixels, enlarged twice. Four chronological columns run from 2024 at left to 1924 at right. Read the visible paved midlines through a junction or the named surface feature. I retained the first interpretation in [screen readings](../../research/r1/eleventh/pilots/reads.txt). At BX10 the eventual point fell only 19.90 px from an earlier control. I excluded that search even though the initial center was farther away.
2. After inspecting both early and late overviews, I specified [eight additional windows](../../research/r1/eleventh/pilots/next.json) at fixed centers before taking the [second readings](../../research/r1/eleventh/pilots/more.txt). These are deliberately exploratory. BK14 had a possible street on the 1924 side but no corresponding modern street. Both rejected searches remain in the raw records. The first estimates of feature type on the search boards are prompts. The final descriptions follow visual inspection. In particular BK07 shows a parking edge and BK10 an apparent walk.
3. I compared all 32 four-date rows and checked marked crops of all retained readings. I enlarged ambiguous positions to 4×. I kept weak marks, including possible wrong-lane or shadow contacts, with explicit cautions. No shifts were selected for small residuals. The [frozen table](../../research/r1/eleventh/pilots/points.json) digest is `83e7eb6d3ec5f5064b3485df09d66b72a2014ab750434012d37dd0f524ff8ea5`. A null means no usable reading. It never means zero offset. The numeric radius is a reading allowance in metres across visible dates. Physical changes, feature misidentification or scan errors can exceed it.

The source edges run from (0,0) at northwest to (1355,1536) in the Bronx and (1536,1287) in Brooklyn. Panel coordinates are continuous. Subtract the panel origin, divide by two, and add the crop origin. Do not add another half-pixel. Horizontal ground vectors use the linear pixel-to-EPSG:3857 image extent then inverse projection and WGS84 geodesics, from the 2024 observation toward the older mark. These geodesic east and north components can differ slightly from scene-grid components. There are no elevation or vertical datum conversions.

## Measured differences

All distances are metres. NW/NE/SE/SW count observed marks by the 2024 image midpoint. Nearest-rank p95 equals the maximum for these sample sizes. The denominator includes every retained 2024 target, even if a historical date was unreadable.

| Area | Earlier year | Read / attempted | NW/NE/SE/SW | Mean E | Mean N | RMS | Median | p95 and max |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BX | 1924 | 8/15 | 3/1/1/3 | −1.21 | −1.37 | 6.38 | 6.25 | 9.68 |
| BX | 1951 | 12/15 | 4/2/1/5 | −1.01 | −3.19 | 6.01 | 3.89 | 12.78 |
| BX | 1996 | 13/15 | 4/3/1/5 | +2.73 | +0.95 | 5.07 | 3.66 | 8.43 |
| BK | 1924 | 6/15 | 2/0/1/3 | −1.84 | 0.00 | 7.87 | 5.91 | 12.00 |
| BK | 1951 | 14/15 | 5/0/3/6 | +1.04 | −4.09 | 7.74 | 6.43 | 15.32 |
| BK | 1996 | 15/15 | 5/0/4/6 | −0.54 | −0.32 | 5.30 | 4.22 | 9.85 |

**Masks and coverage.** The 1924 Bronx stripe spans x=1164.62–1175.56. The nearest kept 1924 mark lies 219.62 px away. Brooklyn bands span y=909.62–918.00 and 1188.40–1202.37. They cut the BK09/BK10 search windows. BK12 lies just 38.13 px below the second stripe and close to the southern boundary. No retained 1924 center lands on a stripe. This does not clear the rest of a patch. In northeast Brooklyn many available intersections were already used, and BK14 failed the modern check. No retained modern reference covers that quadrant. The weak southeast coverage in the Bronx also precludes a distributed test.

## Decision register

| Search | Failure risk | Date | Visible evidence | Alternative explanation | Decision | Constraint | Next independent check |
|---|---|---|---|---|---|---|---|
| BX02, BX15 | Rebuilt path | 1924, 1951 | Wide margins and changing west junction | Shoreline or path realigned | Keep as weak readings | One shared pond family | Parks grading plan with dated boundary ties |
| BX04 | Gate treated as fixed | 1951 | Curving path meets pale strip 12.78 m away | Path or access changed | Do not shift imagery | 1924 missing west arm | Perimeter entry survey |
| BX09 | Corner under shadow | 1924, 2024 | Broad early fork, modern dark western leg | Wrong extrapolation of fork | Exclude from ground fitting | 9.68 m separation | Unshaded approach and dated road plan |
| BX13, BX14 | Midline mistaken for curb | 1996 | Dividers and channelized mouth | Different branch or crossing convention | Keep discrepancies above 8 m | No lane identity | Highway setting-out dimensions |
| BK02 | Weak wedge | 1951 | Deep shadow conceals crossing | Carriageway and short connector confused | Retain 15.32 m discrepancy | No visible corner | Independent surface survey |
| BK04 | Fountain treated as persistent | 1924 | Oval open surface | Later basin installed on new center | Withhold 1924 | 1996 agreement cannot date basin | Compare original fountain setting drawings |
| BK05, BK12 | Wrong pavement | 1924 | North service lane and possible walk at residential tee | Different lane or gap between buildings | Reject as stable ties | Both about 12 m away | Dated cross section and street opening records |
| BK08, BK15, BK16 | Repeated evidence | All | Multiple paths through same broad junction | Related channelization changes | Group together | Branches obscured | Plaza circulation plan with independent monument ties |

All six comparisons exceed the context warning limits of 4 m RMS and 7 m p95 in [G](VISUAL_REVIEW.md). These are candidate separations, with no trusted baseline. No fit, held-out block, leave-one-out result, parcel conclusion or historical acceptance is claimed. Twelve confirmed fit controls and eight additional sealed checks per area and date still need independent documentation. The [Charlotte closure](R1G_PILOTS.md), [address mismatch and Arch shadow](R1J_PILOTS.md) remain separate questions.

## Replay

Run from the repository root with Python and pyproj. Image verification and panel reconstruction additionally need Pillow and the private R1J package. The final command requires a new local output directory. The replay checked each encoded image and decoded RGB hash. I reproduced all eight original panel sheets byte for byte. The negative checks rejected a half-pixel transcription change and a masked reading in each area.

```sh
P=research/r1/eleventh/pilots
python "$P/replay.py" | diff "$P/result.json" -
python "$P/negative.py"
R=/workspace/scratch/r1j/release/pack/review
python "$P/replay.py" "$R" | diff "$P/result.json" -
python "$P/boards.py" "$R" /workspace/scratch/r1k-pilots/fresh-panels
```

Aerial imagery by NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cropped, enlarged and annotated privately. No imagery included here, no new acquisitions, no uploads, no public or community authorization.

## Built viewer check

I inspected all 90 dated pairs from desktop build `aecdd0cde8304b0be65d9881eb5294efc28f3a600db7fa73dd58758dbc2799fc` in six contact sheets of actual-size 204 × 192 px center crops. I opened full screenshots for the BX09 shadow, BX14 lane, BK10 stripe, BK12 possible walk and both areas’ hide, jump and return states. The 90 modern references were visible. The 68 dated readings had orange marks and the 22 unavailable states had none. A separate visual check sampled 12 px radius mint and 7 px radius orange rings around predicted screen positions on the 1360 × 850 desktop captures. No expected ring failed the mean channel-difference check (green minus red for mint, red minus blue for orange, >15). This checks screen addressing at the visible stroke scale only.

Build `d56f9a47` retained the previous circles, connecting line and scale in the Bronx after “Hide marks.” In the revised build both 56 m views cleared those marks. Returning to 3D kept the 1996 aerial separate from the 2024 reference position and 2026 records date for BX16 and BK16. The separate linked views returned to the Charlotte house and the open Arch on 2024 imagery. The wide Brooklyn stripe remains visible above the BK12 mark. It gives no support for street continuity.
