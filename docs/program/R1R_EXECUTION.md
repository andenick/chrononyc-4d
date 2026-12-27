# Street level · R1 investigation 18

**R1 remains open. 0 of 6 rounds accepted.** Keep the level model as the default. Offer the survey camera for diagnosis. Three views put the camera below the model’s common base. The visible seams are a reason to reject the current ground treatment. They do not establish historic grade.

[School and library](R1R_PILOTS.md) · [Bank and Astoria](R1R_ATLAS.md) · [Independent survey comparison](R1R_VALIDATION.md) · [Private replay](R1R_REPLAY.md) · [Frozen protocol](../../research/r1/eighteenth/section/design.json)

## Try the comparison

Open the separate **Street** HTML for an offline split view. Start with the Brooklyn library and slide the divider through the steps. The left side uses the level model, the right uses an observer 1.65 m above 2017 ground. The camera tilts to preserve the aim. Switch the study off to compare the same shift on a simple extruded footprint. Select the 1951 aerial to compare the outline at the plaza. This changes only the right-hand reference, leaving the model in July 2024 surroundings. The sample table gives both survey years and retains unsupported observations.

In **Explore**, choose Check street sightlines → 2024 → Ground profile → 2017 eye. Move the orange sample with the range control or arrow keys. The marker tracks it in the sightline overlay. The two surveys use separate symbols. The rings and dots show where samples exist, with no interpolation. Use only virtual views. Neither the park nor the two positions by Queens curbs have verified field access.

## What the comparisons rule out

| View | 2017 eye relative to modeled base | Evidence and limits |
|---|---:|---|
| Charlotte Street, school front | +1.47 m | The 1924 and 1951 aerials show the old block. The later aerials show different surroundings. The model recesses the central wall. This virtual camera is inside the mapped children’s area. |
| School corner | −0.92 m | The far buildings visible under the school are an artifact. The volume clips at the top. |
| School sidewalk | +1.14 m | The new station clears the mapped children’s area by 6.49 m. Roof and both sides are out of frame. The wall lacks the documented north entrance. The older aerials use the wider front crop. |
| Eastern Parkway, portal | −1.32 m | Both surveys show a climb. The 1924 and 1951 images differ at the library site. The 1951 and later roof outlines cannot fix a threshold. The scheme’s landing appears about 1.67 m too high relative to the modern reference. |
| Library wing | −0.42 m | The openings remain visible in the pilot. The change in tilt cannot resolve the unmeasured earlier ground at the eye. |
| Union Square, front | +1.96 m | Four columns are plausible against the 1907 Wurts print. The setting and framing differ. The earlier survey fails the observer count. |
| Bank corner | +2.01 m | The print shows two faces. The 1912 map and 1917 entry separate 103 East 15th from the bank at that time. The modern lot is deeper. The rear is low but the street return is high. Reject a blanket height change. |
| Astoria, 33-01 | +1.71 m | Hiding neighbors reveals 12,853 target pixels from the survey camera. The side wall largely disappears behind 33-03 in context. |
| Astoria, 33-02 | +1.27 m | The equivalent isolation test adds one pixel. The early aerials show changing roof patterns and shadow, insufficient to date either frontage or infer a doorway. |

The 1924, 1951, 1996 and 2024 OTI aerials and the Wurts print are context. No paired historical street camera was recovered. Read the primary source links, false matches and independent checks in the three reports above. No surveyed door, historic terrain, foliage, person or traffic was added.

## Inspect, correct, rerun

1. A at `858ea1f` applied the frozen observer rule to nine positions. I examined the RGB, false-color ID, depth and aerial pairs. The three negative heights exposed bottom faces. Independent replay found one sampling square clipped the school despite a clear center segment. The corner label crossed zero and the sidewalk slider thumb sat right of the marker.
2. [Revision plan](../../research/r1/eighteenth/section/replan.json) at `5435780`. B excludes the full intersecting square. The school terminal estimate changes from 27.075 to 26.980 m without changing either camera. B also aligns the control to the first and last sample distances, offsets the eye label, adds the earlier flight and opens the portal at the disputed 43 m sample. A displacement of half a metre changes the 31.5 cm discrepancy to 1.5 cm. Keep the disagreement visible. Complete squares end at least 2 m before the aim. Of 152 squares, 146 precede the footprint and 103 are supported by both flights.
3. [Readbacks](../../research/r1/eighteenth/section/metrics.json) cover nine stations × two heights × two geometries × five passes per build. Only the four portal trace images changed. Each rendered pass required three stable reads. All 36 B frames hit the intended center building. The masked survey silhouette differs from the level silhouette by 7,172 pixels for the portal study. At that position 4,174 pixels on the simple volume lie within 1 mm of model zero, versus 14 in the level view. The calculation uses forward depth, inverse view and projection at pixel centers. A near-zero reading can include wall edges. It is a diagnostic count, not a physical measurement.
4. Independent review covered the survey method, pilot and atlas comparisons. All R1Q camera metadata and five-pass hashes matched for 53 standard and 14 study views plus the plate. Browser checks used Chromium software rendering. Both the grade and existing controls passed 48 layouts each across three builds. The book exercised 188 reference selections with networking and WebGL disabled. Managed Chromium refused direct file navigation. QA supplied the unmodified bytes as page content. Physical devices remain untested.
5. Full viewer smoke checks reported 66/66/138/165 and 187/101/121/223 draw calls. LP-00821 and LP-01963 passed 3D and map picks. All 49 optional materials loaded and reverted. No console or page errors in the completed runs. The eight overview captures still show sparse areas and map boundaries. Correct picks do not validate historic coverage.
6. The baseline passed 283 tests and the final build passed 288 plus seven independent fixtures. Research 22/22, Wave 6 5/5 and 11/11, policy 279 tiles and five zero-window protections passed, with zero violations. The existing policy budgets are 14.68 MB active and 19.01 MB total. The separate compact package uses 47,032,311 bytes. **The full default tree uses 81,007,053 bytes, over 45 MiB.** Vite warns about chunk size and pytest reports an anyio deprecation. The protected paths, public assets and R2 distribution are unchanged.

## Next R1 decisions

* Test a local ground surface on the school and library approaches only where independent flanks and grade breaks permit it. Use a held-out measured cross-section. Keep the unmasked control, record the count of through-base fragments and reject any scheme that fills unsupported stair windows or conceals the missing entrance.
* Check the East 15th alteration and rear roof against dated building plans. Test separate low back and high street volumes only with a supported dividing line. Search the Queens 31st Avenue frontages by historical block and lot, old street names and independently dated photographs. Keep acquisition and attribution receipts, including unsuccessful searches.
* Retain the full [program](PROGRAM.md) and [camera plan](../../research/program/camera_plan.csv). Expand beyond these nine positions. Every output still requires lawful historical comparison, correction, rerender and independent review. Physical phones, GPU and cold storage runs, historical source completeness, terrain, budget, human and community gates remain open. No release, outreach or Drive upload.
