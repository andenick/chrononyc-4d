# R1B · Union Square and Astoria boundary inspection

**Private visual triage by an AI reviewer. All 199 records remain open.** No date, demolition, roof partition, ground alignment or release approval follows from these frames.

## Scope and repeatability

I inspected the 658 first-pass PNG comparisons in the two areas as contact sheets, each half reduced from 224 to 120 pixels. The four-date sheets showed 1924, 1951, 1996 and 2024 for one edge record (64 Manhattan, 89 Queens). I separately inspected 46 inside Manhattan targets in 1924 only. This gives 302 and 356 panels respectively. I checked file hashes against the private first-pass manifest and enlarged suspect cases to native pixels. The four detached Brooklyn panels are outside this count.

Use `scripts/qa_r1b_edges.py` with the private build and matching tiles. The filename is `<area>-<pair_index>-<year>.png`. Match the ID before comparing runs. Left is OTI z18 independently sampled with the same window and right is the actual audit view. These share one underlying source. Agreement tests rendering only. Even the maximum per-frame median channel discrepancy of 4/255 in the first pass coexists with missing detail and local discontinuities. Dark untextured strips outside the image plane, e.g. south in MN 089, are bounds.

[Observations](../../research/r1/second/edge_mn_qn/observations.csv) gives one visual cue per **field of view** across the available dates. These are qualitative prompts for inspection. Repeated bays can span neighbors, interior contrast may be shadow, and a linear corridor does not identify tracks. The two damage flags are cumulative. The decision column lists the first triage action only. Counts are 54 masks, one additional band exclusion, four change rechecks and 140 detail holds. A 1951 band flag on a 1924-only record comes from the geometric intersection test below, independent of panel availability. A stripe can appear nearby without crossing the selected feature (MN 025 and 067). All 54 selected intersections in 1924 remain masked. Orange-pixel counts describe detectability in the original QA capture only.

## A second discontinuity in the 1951 source

I saw a horizontal break in both halves of MN 039 and 096 at 5 and 3 West 16th Street, near the top of MN 077 and near the bottom of MN 050. At the center column of each source crop, approximate **raw mosaic** points are respectively (177,543), (196,543), (1282,544), (1261,544), ±2 px for observation and sampling. MN 050 shows the break outside its target. MN 077 grazes the proposed guard.

I checked the unwarped 1951 mosaic assembled from the [OTI receipts](../../research/r1/second/tiles/receipts.json), z18 XYZ 77191–77196 by 98535–98541, width 1536 and height 1792. Origin is the upper left pixel edge, x east, y south. In each successive 128-column strip, take median absolute grayscale difference between adjacent rows within Python slice 536:553. The peak occurs between rows 542 and 543 for the first nine strips, 543 and 544 for the last three. Peak magnitudes from west to east are 22, 48, 10, 7, 35.5, 31.5, 20, 34.5, 5, 49, 21 and 10. The line continues across street and roof patterns and falls within tiles, away from the 256-pixel boundary.

[Candidate exclusions](../../research/r1/second/edge_mn_qn/source_1951.csv) gives bounds of intersections of all Union Square scene polygons with the full-width raw strip y in [540,547), a two-pixel guard around the implicated rows. Reproject local vertices via scene extent in EPSG:32618 to EPSG:3857 and apply the z18 tile transform before intersecting. This flags 21 records including overlapping former geometry, not 21 independently confirmed structures. The strip is a sampling precaution only. Registration error, roof displacement and object identity remain unresolved outside it as well. Reject control points and linework from this strip pending another scan. Preserve raw sources and do not shift the scene to hide it.

## Findings and next tests

* **MN 014 and 018** share a nearly textureless dark patch in 1951 and heavy shade in 2024. Two selected boundaries are easy to confuse. Seek independent street or tax records before tracing either.
* **QN 002** shows crossed pale lines beside a broad corridor in 1924 and a long roof-like form in 2024. Neither the present perimeter nor the lines date a rail or building feature.
* **QN 003** (BIN 4619476) has a paved-looking field with small vehicle-like shapes in 1996 and a distinct light roof with recesses in 2024. Prioritize dated construction documents and intermediate orthos. Do not backfill the current outline.
* **QN 084 and 085** are adjacent former records. Light narrow roof forms in 1996 contrast with a shared mottled brown patch flanked by bright roofs in 2024. Check dated removal and successor records separately. Neither an exact removal year nor one merged replacement follows.
* **QN 078** has only 8.2 m maximum dimension. Even small displacement moves the target between neighboring surfaces. Reject door, accessory use and individual edge identifications.

## Capture revision

Initial crops were shorter than the target maximum dimension for MN 023, 024, 069, 097 and QN 002. I re-opened revised native panels 023/2024, 024/1996, 069/1924, 097/2024 and 002/1924. The wider views include the selected perimeter. At MN 004/1924, 014/2024, 018/1951 and QN 022/1951, the thicker orange stroke with dark casing distinguishes the selection much better. At QN 003/1996 the contrast with the later roof remains worth pursuing. Use the unobstructed source half to inspect details under the stroke. This was targeted revision verification, not a second exhaustive visual pass.

## Manhattan third pass

I visually compared all 320 Union Square panels for 118 targets in pairs3 on eleven sheets at 120 pixels per half, placing source, previous app and current app together. I reopened all eight newly represented targets at 224 pixels per half. The [crosswalk](../../research/r1/second/edge_mn_qn/union_pass3.csv) joins pairs-final to pairs3 by record ID and year. Indices in this section refer to pairs3 only. All compared files matched their manifest hashes. All 302 common source halves were pixel-identical. Of the corresponding app halves, 287 were identical and 15 changed. All changes and 18 additions were in 1951. Ten additions cover previously reviewed targets in another epoch.

The 21 flagged 1951 IDs match the earlier independent exclusion list exactly. Three of the 15 changed pairs (043, 084 and 104) directly involve flagged targets. A band visible elsewhere in a frame need not touch the selection, as at 054 near the lower edge. To check placement, I projected each flagged capture center from scene UTM to the raw tile grid above and estimated raw rows per display pixel by moving one span/224 south. The expected center row in zero-indexed panel pixels is 111.5 + (543.5 − raw center row) / rows per pixel. Against the median row of pink pixels (R−G > 30 and B−G > 10 on the 8-bit app half), maximum absolute discrepancy was 0.41 display pixels. This tests rendering only. Ground registration remains open.

* At 005 the seam crosses the upper shoulder of a notched outline. At 070 it cuts across the upper notch. At 035 it crosses a pale wing near an inward bend.
* Narrow adjacent 016, 033 and 071 share the same break high in their outlines. Treat them as one image artifact for attribution purposes.
* At 082 the break crosses a pale field with dark spots near an angled recess. At 103 the mostly dark field offers little contrast and the strip grazes the western tip. Neither supports tracing a precise setback.
* At 090 and 112 closely overlapping views must not be counted as independent evidence. Retain exclusions and seek another scan before accepting any edges. No historical identity, building date or removal date is approved by this comparison.
