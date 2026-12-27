# R1 opponent review · Charlotte Street and Eastern Parkway

**The images show more than the selected models cover, while some models extend beyond the images.** Most importantly, 31 visible-filter records have no overlap with the comparison rasters. A date-filtered selection can legitimately identify a modern record there, but no historic roof comparison is possible. The 1924 sources also contain long straight artifacts. Preserve the seven disputed-geometry holds. No shot family or reconstruction round is accepted by this review.

## What I inspected

I inspected the two 1440 × 900 desktop sets from the private `/workspace/scratch/r1-run/verified/` directory. For each area these are five source frames, their five corresponding outline views, a 1924/2024 swipe, a massing view and a selected record. All 26 frame hashes matched `frames.json`, all recorded 1–3 draws and all had `accepted=false`. This was a review of the supplied captures, with no new browser or device run.

I compared the rendered frames with the compiled `revision` inputs and the wider USGS crops. The eight OTI PNGs, two projected map images and two original USGS source files match the hashes referenced in the scene manifests. OTI credit goes to the NYC Office of Technology and Innovation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with the review copies cropped and registered. USGS provides a separate source family at 1:24,000. The map margins identify different dates for photography, roads and publication.

| Pilot | Independent USGS source | Printed chronology | Safe comparison |
| --- | --- | --- | --- |
| Charlotte Street | [Central Park 122894](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Central%20Park_122894_1947_24000_geo.tif) | 1941 photography, 1943 road data, 1947 edition | Crotona Park edge, road bends and broad block pattern |
| Eastern Parkway | [Brooklyn 123124](https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/NY_Brooklyn_123124_1947_24000_geo.tif) | 1940 photography, 1942 road data, 1947 edition | Plaza, radiating streets, broad institutional and park context |

The USGS labels, contours and generalized block symbols cover physical detail. A map edition cannot date a single roof. The two `mass` and `selected` pairs deliberately show 2026-12-26 records over 1924 imagery. The separate dates are visible. Neither pair is a 1924 reconstruction.

## Two newly observed limits

**Footprints outside the comparison ground.** The desktop massing frames show detached blocks over the dark area beyond the image plane. I checked each compiled scene's `parts` against its exact `box` for 2026-12-26 with [disputed records hidden](../../viewer/src/scene/EvidenceHolds.ts). I constructed polygons with their holes, unioned parts by record, and counted records covered by, disjoint from, or crossing the rectangle. These are plan footprints. They do not measure how far a roof mesh or shadow extends.

| Area | Filter count on screen | Fully covered | Crosses edge | Wholly outside |
| --- | ---: | ---: | ---: | ---: |
| Charlotte Street | 179 | 160 | 5 | 14 |
| Eastern Parkway | 93 | 73 | 3 | 17 |

Examples include 847 Jennings Street, BIN 2086715, and 135 Eastern Parkway, BIN 3029628. The latter cannot be evaluated in these crops for V-BK-07. This gap is distinct from the [pilot audit's](R1_PILOTS.md) 414 and 101 dossiers without tile leaves. Mark full, partial and absent image coverage per selected object. Keep geometries intact. Expand the reference extent before treating an outside object as visually verified.

**Straight lines in the supplied rasters.** The 1924 Bronx image has a near-vertical white stripe close to the eastern edge. The 1924 Brooklyn image has a near-horizontal light line crossing the park and lower part of the reservoir. The Brooklyn USGS sheet also contains a straight pale line. All three exist before geometry is added. The following measurements use zero-based coordinates of the staged 768 × 768 inputs. I compared each line's grayscale value with the mean three pixels to either side, perpendicular to the line. The last column counts samples with a difference exceeding 25 gray levels across the full indicated row or column.

| Input | Strongest local band in six 128 px spans | Diagnostic transect | Bright fraction |
| --- | --- | --- | ---: |
| BX OTI 1924 | x 675–677 | x 677 | 100% |
| BK OTI 1924 | y 635–636 | y 635 | 83.3% |
| BK USGS 1947 | y 621 | y 621 | 74.0% |

These transects flag visible artifacts. Their production cause is unresolved. Exclude the affected bands from edge fitting and historical tracing until the original scans or alternate coverage resolve them. In particular, do not trace a wall across Mount Prospect from the straight line. The map line and the aerial line occur at different locations on the review grid.

## Side-by-side findings

| Source and comparison | Charlotte Street | Grand Army Plaza and Eastern Parkway |
| --- | --- | --- |
| 1924 image versus outlines | Numerous deep, closely spaced roof rows follow streets south of the curved corridor. Few receive cyan polygons. The large stepped footprint just north of the curve is much easier to relate to the image than the smaller rows. Empty overlay areas cannot imply clearance. | The broad central oval is plain. A dark, pierced shape is visible south of it near the small Arch outline. A dark rectangular basin lies southeast. The held reservoir lacks a cyan outline even though water-like tone is conspicuous. Withholding the geometry avoids an unsupported placement. |
| USGS image versus outlines | The wider crop shows Crotona Park and the corridor bend. The north-central stepped footprint lands partly on the light park side of the printed boundary, while its aerial counterpart sits by the roof group near the edge. Treat this as a map-versus-outline disagreement. It cannot establish a school move or a map correction. | The printed plaza name, a cross and the 143 label crowd the Arch area. Northeast row outlines cross both pale street symbols and black blocks. The wider sheet establishes the road fan, with insufficient detail to locate each pier or distinguish a street railway's operating dates. |
| 1951 image versus outlines | Dense parallel rows remain. At the bend a cyan curved corner reaches into a bright road margin. Deep shadow, planimetric error and changed curbs are alternative explanations. The central blocks are still largely without outlines. | Paths and a central feature become distinct in the oval. The earlier dark basin gives way to a mottled, rounded open area. A broad institutional roof occupies the wedge by the plaza. The Library outline broadly follows that wedge. Neither the changeover date nor the fountain center follows from this comparison. |
| 1996 and 2024 image pairs | Small separated houses and yard gaps replace much of the earlier continuous roof pattern. Several runs correspond visually with candidate outlines. The road edges and large buildings near the top provide better starting references than an individual small roof. No image in this sequence records the 1977 or 1980 shell state. | The central axis, road loops and library wedge persist. Trees, shadows and surrounding roofs vary. The 2024 Arch vicinity is dark, with a small cyan outline near the ground end of that shape. Its visible dark extent cannot supply a second ground anchor. |
| Swipe and selected 3D | The swipe juxtaposes different block patterns. The selected small orange solid is **modern** BIN 2010282, BBL 2029660032, with a 1985–2026 modeled interval and a 5.46 m model height. Its placement over a long 1924 roof strip cannot identify a historical street number. | The selected orange Arch, BIN 3347227, retains an open passage. The dark 1924 feature extends beyond it to screen right in this oblique view. A draped image already contains relief and shadow. Moving the Arch toward that dark region would confuse the ground and projected image. The displayed 27.8 m is a model value. |

## Highest-value next comparisons

1. **Re-establish the ground and image support first** for V-BX-01, V-BK-01, V-BK-07 and V-BK-11. Add the exposed perimeter blocks to each source window and retain a collar. Replay all 272 records in the two modern filters. Expect no unsupported comparison without an explicit coverage warning. Mask the straight artifacts. Reserve independent unchanged ground corners and disjoint faces before fitting. Validate against [the G protocol](VISUAL_REVIEW.md). The pilot team's reused control stress test is useful context, without independent acceptance credit.
2. **Resolve the 1565 identity before reconstructing the shell** for V-BX-02/03/04/08/12. Compare the current address location with the proxy near the bend in a matched overhead view. Require dated lot-change records and a permitted, independently located street image. Test the missing modeled interval from September 1980 through February 1984 in both time directions. Keep the disputed states hidden by default. Historical loss, cause, occupancy and personal conduct cannot be inferred from these images. Community review remains open.
3. **Separate Arch base position from the historical shadow** for V-BK-02/03/12. Mark both pier contacts independently. Obtain a verified same-exposure caster, height and receiving plane or independently established solar geometry. Hold the 1924 Arch shadow out of the solve. Compare the measured tip only after an independent fit. Separate the 1892 structure and later sculpture phases before testing early silhouettes.
4. **Resolve the basin, Library and plaza as separate features** for V-BK-04/05/06. Obtain original dated works plans and independently locate the water edge, walls, gatehouse, fountain and six entrance bases. Test the model, terrain, water and effects together across the year boundaries. Verify the Library opening independently of the reservoir retirement. An omitted basin or fountain must remain explicitly disputed.
5. **Keep both rail alignments provisional** for V-BX-06 and V-BK-09. Locate dated street track charts and removal or service records before tracing rails. Printed hatch marks, a parallel corridor and a road legend year cannot determine alignment, vertical separation or dates of operation by themselves.

The selected frames cannot verify continuous time scrubbing, ray picks, independent reprojection, real-device interaction, seasonal state, night lighting or a human reviewer’s decision. Those remain separate checks in the [camera plan](../../research/program/camera_plan.csv).
