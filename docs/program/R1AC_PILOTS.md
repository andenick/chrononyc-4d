# R1AC • Where the Boston Road roof stops

**A continuous high roof at 1500 Boston Road conflicts with two recent scans.** The GLB covers 23 low cells found in 2013–14. Eighteen of them are low again in 2017. A two-metre shift east scores even better, so keep the observation separate from any cut in the building. The test cannot date a 1977 roof, place a courtyard wall or establish an entrance. Retain the lot 1 versus 17 discrepancy and the chronology holds.

## Design and inputs

The [freeze](../../research/r1/twentyninth/pilots/design.json) followed [R1AB](R1AB_EXECUTION.md). I had seen all four aerials and the 20.69 m tile height. The measurements were new. The first script stopped at a digest check. I had transcribed 62 hex digits for the scene. The script explicitly restores the omitted `ef` before comparison with both the R1AB B file and R1Y pinned R1X scene. The original design remains unchanged. This was a transcription error, independent of the measurement.

I used the NOAA Office for Coastal Management EPTs [USGS Post Sandy 2013–14, 4920](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/4920/ept.json) and [NYC Topobathy 2017, 9306](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9306/ept.json). The [script](../../research/r1/twentyninth/pilots/recess.py) verifies cached source hashes and point counts, drops withheld points and limits absolute Z to −3 through 115 m. It uses EPSG:6347 through Web Mercator to the existing local box. Horizontal registration and the shared city footprint remain unverified. The flights differ in sampling density. Neither gives a simultaneous roof and street photograph.

The exterior 8 m ring around BIN 2010278 gives class 2 ground medians 23.45 and 23.50 m. Each flight uses its own reference across the entire study rectangle. A relative negative value can occur on falling ground. In [profile.csv](../../research/r1/twentyninth/pilots/profile.csv) rows label lower-left corners of 1 m squares, east and north, x in [−21,27) and y in [−88,−32). Each flight has a first-return count and relative median height. A blank means no first return. Both had complete local packet inventories. The older survey populated 2,563 of 2,688 cells, the newer all 2,688.

## The falsification test

I used a four-connected group of at least four squares with centers inside the 1 m inward buffer, at least two first returns per cell and median no higher than 16.69 m. The largest low group in the older flight contains 23 cells. No supported cell reached the symmetric high threshold of 24.69 m in either flight. In [polygons.json](../../research/r1/twentyninth/pilots/polygons.json), preserve the hole in the older polygon. Coordinates are local scene metres. Each polygon describes a particular sample. They are unsuitable as architectural outlines.

| Older group tested on 2017 | Low cells of 23 | Median pooled height | Multiple-return pulses |
|---|---:|---:|---:|
| Fixed | 18 | 2.27 m | 27.8% |
| 2 m west | 10 | 20.95 m | 17.7% |
| 2 m east | 19 | 2.21 m | 16.2% |
| 2 m north | 13 | 21.15 m | 31.7% |
| 2 m south | 18 | 2.24 m | 13.6% |
| 20 m east | 23 | 13.43 m | 71.1% |

The off-site control illustrates the danger of using low returns as an identifier. At 20 m east the older scan also passes in 22 of 22 supported cells, with 85.6% multiple-return pulses. Foliage or mixed edges could explain splitting. The fixed 2013–14 group itself has 2.4% such pulses and pooled median 4.74 m. Near walls, pooled points mix low and high surfaces. In 2017 the fixed group's p90 still reaches 21.96 m.

The newer scan alone joins **71** cells. Only 34 had enough older first returns to test, 27 of those were low. This reverse check is exploratory. The union of horizontal GLB faces at least 20.68 m high covers 757.10 m², including both groups and the entire 719.90 m² inventory outline. Eighty-six tall wall triangles spanning at least 10 m project to 108.03 m of distinct linework. Neither low group intersects any of that length. The asset supplies a solid roof across the gap with no corresponding tall internal wall. These are checks of staged model bytes.

### Read the sections

I chose two cross sections after inspecting the fields. On row −72 at x=4 and 5, both cells measure 2.18 m in the older flight and 2.17 m in the newer one. At x=0 the readings are 21.05 and 20.99. At x=6 they are 11.30 and 10.93, suggestive of a mixed edge. On row −65 at x=1 through 3 the older flight has **no first returns**, the newer one records −0.46, −0.50 and −0.54 m. Either filling the missing cells up to the roof or carrying the modern depression backward would misstate the survey.

At y=−64.5 the horizontal GLB cross section extends from x=−11.86 to 15.89, the city outline from −11.54 to 15.52. The newer high cells run from −12 to 0 and 5 to 15 by lower-left index. At y=−71.5 the GLB extends to x=17.87 but the last newer high bin is at 8. Excluding the newer low group and its 1 m fringe, the fraction of first returns at or above 16.69 m drops across consecutive one-metre bands from 86/92% two metres inside to 64/70% just inside, 22/29% just outside and 1/1% beyond one metre outside. This supports a broad edge. Slant, mixed heights, overhang and coordinate error prevent fitting a vertical facade.

The eroded neighboring footprints give 4.83/4.83 m at 1510 Boston, 5.12/5.07 m at 1565 Charlotte and 23.22/23.20 m at P.S. 61. The school p10 is only about 10.1 m in both surveys. A single median masks genuine variation there, just as the target medians 20.98/20.94 obscure the recess.

### Visual checks

I inspected four fixed 72 m NYC OTI windows with and without the inventory outline and survey groups. The 1924 light shapes at the bend and 1951 dark arc do not delimit the roof. The 1996 roof appears shifted relative to the inventory. A narrow recess is visible in 1996 and 2024. The recent low group follows part of the 2024 indentation and extends across bright roof pixels at its southern end. Roof lean or differential registration remains possible. No fitted shift, dates of alteration, story count or ground-level courtyard follows. See [R1X](R1X_PILOTS.md) for contrary records.

## Brooklyn • pavilion versus canopy

Using [R1AB](R1AB_PILOTS.md) marks, exterior 6–14 m ground rings and 2 m cores, all 33 and 88 east first returns fall within 4–7 m. Zero and 1.1% of pulses split. The west core falls in range only 84.4/65.1% of the time. West outer rings at radii 4–6 m contain 35/78 and 60/91 populated one-metre bins with medians above 9 m. Multiple-return fractions reach 43.7/64.7% versus 8.3/21.3% east. The failed mark and both translated east and west cores have no 4–7 m returns. Retain a compact elevated east candidate and flag western canopy risk. Aerial shadow alone cannot generate elevated returns. The observations do not locate supports.

## Decision log

| Test | Risk | Challenge | Observation | Alternative | Decision | Limit | Reopen with |
|---|---|---|---|---|---|---|---|
| Digest | Bad source | Check full length | Missing pair | Byte change | Verify against two pinned copies | Manual transcription | Generated digest manifest |
| Roof | Solid model | Older sample | 23 cells low | Multiple surfaces | Challenge closure | Mixed returns | As-built section |
| Repeat | Observer bias | Newer sample | 18 repeated | Moving shadow in imagery | Retain signal | No wall proof | Oblique imagery |
| Offset | False precision | East shift | 19 repeated | Sampling phase | Reject fitted alignment | Shared coordinates | Ground targets |
| Neighbor | False positive | Offsite threshold | All low | Canopy | Reject classifier alone | Multiple returns | Leaf-off observations |
| Facade | Exact wall inferred | Edge bands | Progressive change | Roof overhang | No relocation | Aerial occlusion | Terrestrial survey |
| Date | Modern roof backdated | Four aerials | Early ambiguous arc | Different roof | No 1977 edit | Image registration | Dated building plans |
| Pavilion | Symmetry assumed | Compare inner and outer profiles | Western splitting | Mixed canopy | Retain hold | No footing | Dated measured elevations |

## Replay

From checkout root with the prior caches. [Results](../../research/r1/twentyninth/pilots/results.json) include source packet and image hashes. `low_4920` and `low_9306` in the CSV indicate membership of each largest group. Computation uses unrounded values. The UI transfer file contains [x, y, count, relative median] for populated cells only.

```sh
s=/workspace/scratch/r1ac-pilots
d=research/r1/twentyninth/pilots
PYTHONPATH=/workspace/scratch/r1h-atlas/lib:scripts:src PROJ_NETWORK=OFF .venv/bin/python -B "$d/recess.py" "$s"
for f in polygons.json profile.csv results.json; do cmp "$s/$f" "$d/$f" || exit 1; done
```

The generated comparison image remains in private scratch. All [seven questions](../../research/r1/twentyninth/pilots/review.csv) remain open. No approval, public distribution or asset change.
