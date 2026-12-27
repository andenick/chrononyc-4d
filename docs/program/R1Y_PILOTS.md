# R1Y | Nine withheld pilot sites and the independent desktop check

Keep all nine out of the ordinary chronology. The strongest new date constraint is on **2117970**, where a raised surface persists in the 2017 survey and painted courts cross the footprint in the 2024 mosaic. The 1996 appearance, later demolition permit and changed surface constrain a sequence. None certifies an event day. For 1425 Charlotte the evidence distinguishes two structures without settling which work was filed. At Bailey the strongest visual landmark lies outside the model.

## Independent observations

The frozen [design](../../research/r1/twentyfifth/pilots/design.json) precedes the pilot measurements. From the R1X pack I took the six Bronx and three Brooklyn primary UIDs with empty default schedules. I checked the 36 NYC OTI panels in both unmarked and marked views, plus live 2010282 for comparison. Orange denotes the disputed polygon and cyan marks comparison shapes eligible on 2026-12-26, even when overlaid on older images. Magenta marks Parks points and, in a supplementary check, column base projections. No shape was realigned. No mapped gap flagged these nine IDs. Historic shadows, scan loss and roof displacement still limit visibility.

| UID or BIN | 1924 | 1951 | 1996 | 2024 |
|---|---|---|---|---|
| 2117970 | Crosses several roof-like patches | Bright patch and dark edge | Long pale form along most of tilted outline | Painted courts run across it |
| 2088011 | Pale rough patch by dark band | Alternating bright and dark blocks | Tan rectangle among similar roofs | Gray roof with separate rear patch |
| 2127567 | Narrow dark strip, bright edge | Dark above pale strip | Narrow tan roof by darker roof | Thin brown strip by deep shadow |
| 1565 tenement | Diagonal break crosses box | Brilliant white patch south, dark north | Walk and road margin | Avenue edge and frontage |
| 1565 ruin | Same rectangle and break | Same ambiguous bright patch | Crosses path | Crosses pavement |
| 1565 ranch | Smaller box over same edge | Mixed tones inside box | Straddles pale path | Mostly between roofs and road |
| Live 2010282 control | Dark edge and lighter patch | Bright transverse patch | Tan roof among similar roofs | Muted gray rectangle in row |
| Bailey | Pale field | Dark small oval west of box | Blue teardrop west of box | Dark inset in paved island west of box |
| Columns | Several thin projected shadows | Crossroads and indistinct paths | Dark narrow marks across divided paths | Shadows straddle paved crossing |
| Reservoir | Western basin wall cuts rectangle | Curved boundary and mixed tones | Path through lawn and canopy | Path with irregular shade and bare branches |

The full R1X comparison intersection test found **zero** overlap above 0.10 m² with default snapshot rows for all nine. That sample omits buildings. Its nearest eligible row to 2117970 is 22.824 m away, yet municipal school 2010273 is only 9.046 m away. The tenement and ruin coincide over 240.850 m² and enclose the ranch's 107.814 m². This exact overlap is a warning about copied geometry. It supplies no evidence of continuous use.

## Independent flight checks

I supplemented pinned local NOAA EPT packets with [28 official 2017 packets](../../research/r1/twentyfifth/pilots/receipts.json), 6,272,092 bytes. The [results](../../research/r1/twentyfifth/pilots/results.json) preserve SHA-256 values, raw first-return classes, unsupported controls, absent hierarchy nodes and a 20 m east counterexample per polygon. Flight keys 9306 and 4920 refer to 2017 and 2013–14 respectively. Horizontal EPSG 6347 points pass through Web Mercator and the scene extent into local coordinates. This inherits the scene approximation. No additional alignment control was applied.

I removed withheld samples and restricted absolute elevation to −3…115 m. First returns in a 0.5 m eroded interior and class 2 ground in the 8 m exterior ring each need at least ten occupied local one-metre squares. Percentiles weight returns, not occupied cells. Each statistic subtracts the ring median. Ground relief is its P90 minus P10. There are no missing planned 2017 nodes over those nine interiors and rings. Partial 4920 coverage at 2088011 and 2127567 and incomplete east controls are explicit in the JSON. Neither flight provides a dependable building class here. First returns include canopy and street objects. A supplementary count above 4 m challenges raised models without becoming an admission rule.

| ID | Test | Observation | Control | Limitation | Decision | Risk | Next check |
|---|---|---|---|---|---|---|---|
| Y1 | 2117970 | 2017 median and P95 5.00 and 5.38 m, 15,230 of 15,339 above 4 m | Separate school 2010273 median 12.02 m on partial data | 4920 had only seven local ground cells before packet recovery | Keep held | Shared 1931 lot date and 2020 DM filing could misdate both | Match closeout and campus plan |
| Y2 | 2088011 | 4.74 and 5.38 m, 1,480 of 1,509 above 4 m | Same-lot 2117978 8.59 m away, 3.15 and 3.65 m, zero of 640 above 4 m | Neighbor 2088010 also elevated | Keep held | A 12 ft job height matching the smaller roof cannot reassign DOB job 200680325 | Approved site drawings |
| Y3 | 2127567 | 1.71 and 4.89 m, relief 2.89 m | East median 2.83 m on incomplete data, neighbor 2010268 only 0.404 m away | Grade, tree and wall ambiguity | Keep held | Spurious 1940 default | Boundary survey and dated footprint |
| Y4 | 1565 old pair | 773 class 2 of 2,242 first returns in 2017 | Centroids 101.689 m from live BIN | No 1977 aerial tested | Keep both held | Duplicate box could simulate continuity | Independent dated lot plan |
| Y5 | Ranch | Medians 0.30 and 0.62 m in successive flights | Live BIN 103.457 m away, 4.98 and 4.93 m | Similar neighboring roofs | Keep held | Moving proxy by address alone | Confirm historical frontage chain |
| Y6 | Bailey | Parks 70 is 20.166 m from centroid and 8.980 m outside edge | Six-metre disks at Parks and box centers give P95 8.94 and 18.27 m in 2017 | Foliage dominates high returns | Keep held | Confusing trees for sculpture | Survey basin and support separately |
| Y7 | Columns | Just 19 of 7,047 first returns above 4 m in broad rectangle | Shifted P95 0.38 m close to original 0.41 m | Small bases sparse | Keep held | Six modeled supports could be mistaken for a surveyed line | Obtain individual base survey |
| Y8 | Reservoir | Ring relief 11.70 m | East P95 22.71 m near local 22.11 m on incomplete offset data | Slope and canopy dominate | Keep held | Earlier basin inferred from tree returns | Dated grade sections |

The supplementary six-base check uses open-bottom ground edges decoded directly from the locked GLB. Both outer pavilions have 48 occupied interior cells apiece and zero of 293 and 282 first returns above 4 m in 2017. The four smaller bases yield only 6, 8, 7 and 7 occupied cells. In the 2024 view the box chain crosses pavement with narrow shadows nearby. A shadow does not locate its casting base. See [R1 pilots](R1_PILOTS.md) for curb conflicts, [R1X pilots](R1X_PILOTS.md) for AP, OTI and DOB source limits and [R1B tiles](R1B_TILES.md) for mosaic provenance. All outcomes remain private and open.

### Follow-up on Bristow

The first 4920 attempt lacked a hierarchy branch and reached only seven local ground cells, below the frozen threshold. I added [eight earlier NOAA files](../../research/r1/twentyfifth/pilots/earlier.json) totaling 1,425,132 bytes with a fixed priority for Bristow. This removed all missing 4920 nodes from its tested window. On 1,048 interior and 1,044 ground cells the median and P95 are **5.01 and 5.40 m**, close to the 2017 result. The east-shift median is 0.16 m with P95 12.75 m. The nearby school has a median of 11.77 m in its partial 4920 sample. A substantial raised surface persists over the disputed 2117970 footprint across both campaigns. Its removal date remains unknown. The same retrieval yielded a smaller 3.16 m median at rear garage 2117978 and 4.68 m at 2088011 on partial earlier coverage.

## Four-area independent display test

The [pixel protocol](../../research/r1/twentyfifth/pilots/pixel-design.json) freezes a separate display check using the R1X pack, R1X schedule and R1Y captures. The tool takes CSS panel rectangles from the browser. It recomputes held bounds, midpoint, square width and maximum-intersection current UID independently of the viewer catalog. It checks all four source and screenshot digests, year order, trace and frame metadata. A 4 px lattice of clean RGB samples is projected back to each full OTI source, excluding the caption, frame edges and out-of-image samples. The closest sampled source tests the epoch. Compression and resampling prevent a bytewise image test.

I sampled all ring edges at intervals up to 0.5 CSS px and compared projected positions to JPEG pixel centers. Gold or teal pixels must change by more than 20 channel levels from clean imagery to count. Off-frame samples, the outer eight pixels and top-left 72 × 43 caption region are excluded before measuring Euclidean distances. The +20 px east control uses only positions valid before and after displacement. This tests ink location in the supplied desktop captures. It cannot establish geodetic registration, completeness of the current inventory, identity, historical validity, or phone behavior.

[B results](../../research/r1/twentyfifth/pilots/b.csv) for index 366c8d6f. The first run of the checker addressed the wrong columns of its own result array. Fixing those indices and replaying against the same images left the thresholds unchanged.

| Scope | Held panels | Current panels | Worst line P95 in CSS px | Lowest displaced P95 | Worst clean RGB mean absolute difference | Smallest advantage over wrong year |
|---|---:|---:|---:|---:|---:|---:|
| Bronx | 24 | 0 | 0.604 | 17.773 | 5.454 | 24.775 |
| Brooklyn | 12 | 0 | 0.587 | 19.218 | 4.459 | 16.353 |
| Manhattan | 76 | 72 | 0.607 | 16.205 | 8.027 | 30.970 |
| Queens | 64 | 60 | 0.607 | 16.020 | 6.718 | 38.653 |

All 176 held panels retained all 150,752 ring samples. The 132 current panels lost 2,288 of 144,800 samples outside the frame and 676 to the edge or caption exclusion. The losses affect four Manhattan comparisons. The largest is 5zhs-2jue-693442-0 with 425 off-frame and 52 excluded of 2,179 per panel. Its visible line passes. Never interpret these windows as containing every edge of the modern shape. The 11 held shapes lacking a current match did not offer a current image. Independent replays should preserve that distinction.

### Final viewer

For index 0593ca9d1cc23fec5dae39be46705b1d133fdbc79daa6c88c8ea3ffcc7429f43 the [final measurements](../../research/r1/twentyfifth/pilots/final.csv) are byte-identical to B. The final replay passed all 308 outline panels and rejected all 308 displaced controls. A smaller P95 than a pixel describes proximity to a thick line, not registration accuracy. The final desktop held screenshots for all six Charlotte and three Eastern Parkway cases show the expected four epochs, disabled current option and cautionary text. The pale 1996 roof, later courts, narrow Stebbins strip, similar Charlotte roofs, 1565 path crossing, off-center fountain and reservoir crossing are all visible without clipping the held trace. The identical older 1565 rectangles repeat the image legitimately. Read their record names and modeled date ranges to distinguish them.

**Open identifier issue.** In eastern_pkwy-02-held.jpg the footer still prints LP-00902 from the dossier. The Prospect Park scenic register carries LP-00901. Withhold that footer identifier or explicitly mark it disputed until designation review. Neither code proves the exact six bases. The camera and line checks do not test legal designations. No viewer change was made here.

## Replay

Use the project Python environment with laspy and its lazrs backend, NumPy, SciPy, Pillow, Shapely 2 and pyproj. Keep the original local caches from R1I height, R1J pilots, R1Q pilots and R1W Brooklyn alongside the private R1Y directory. Only the optional acquisition scripts access the public NOAA bucket. Existing packet bytes are reused. Results are for the pinned caches, including recorded holes. A different subset needs a separate diagnostic.

```sh
D=research/r1/twentyfifth/pilots
S=/workspace/scratch
X=$S/r1x/viewer/pack
Y=$S/r1y-pilots
export PROJ_NETWORK=OFF OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$S/r1h-atlas/lib:scripts"
P=.venv/bin/python
mkdir -p "$Y"
# Only needed if the extra local NOAA packet files are missing
# "$P" -B "$D/acquire.py" "$X" "$S" "$Y"
# "$P" -B "$D/earlier.py" "$X" "$S" "$Y"
"$P" -B "$D/study.py" "$X" "$S" "$Y" > "$Y/replay.json"
cmp "$D/results.json" "$Y/replay.json"
"$P" -B "$D/pixels.py" "$X" "$S/r1y/b/capture" "$Y/b.csv"
cmp "$D/b.csv" "$Y/b.csv"
"$P" -B "$D/pixels.py" "$X" "$S/r1y/viewer/capture" "$Y/final.csv"
cmp "$D/final.csv" "$Y/final.csv"
"$P" -B -c 'from r1u_coverage import load,Path; print(len(load([Path("research/r1/twentyfifth/pilots/review.csv")])))'
```

The private scratch directory also contains ten labeled-by-filename diagnostic montages. No imagery or LAZ files are part of this evidence folder. Fifteen review observations span fourteen unique cells and all remain open.

## Revision check | 531cc2db

The revised private capture supersedes 0593ca9d for the display issues above. I compared the SHA-256 manifests and decoded JPEG differences in `/workspace/scratch/r1y/{viewer,revised}/capture`. The revised report SHA-256 is `aa3480ee228ec2da8d534a89e400bba8a08a04745850c897aa69353e66e3857a`. Of 137 files, 105 changed. I inspected the changed record text for every affected desktop case, the two changed 320 px phone frames and the two changed image-failure frames. All **484 desktop panel rectangles** were byte-identical after RGB decoding, across 176 clean, 176 withheld and 132 current panels.

* Bronx had 0 changes in 16 captures. Brooklyn had 2 in 10. The columns record now reads “Disputed landmark reference” with its record key. This resolves the earlier footer disclosure issue. The landmark association remains open.
* Manhattan had 56 changes in 60 and Queens 47 in 51. For all 33 matched cases I independently intersected the frozen R1X polygons eligible on 2026-12-26 with the held shape. The counts above 0.01 m², leading BIN, intersection as a share of the held area and intersection as a share of the combined union agreed at the displayed precision. Several 100% readings are rounded and indicate coverage. They cannot establish identity.
* Three second-place overlaps met the 10% disclosure threshold. Union Square 08 gives BIN 1087083 at 20.7%. Astoria 04 gives BIN 4530092 at 19.7% and Astoria 16 gives BIN 4538648 at 47.3%. The next highest undisclosed value was 9.547%. The two near-equal shares of 50.4% and 47.3% in Astoria 16 are a useful warning against matching on overlap alone.
* **Three current polygons extend outside the frame.** Dividing the current polygon area beyond each held-centered square by the full current polygon area yields 0.3381%, 0.2664% and 6.5844% in Union Square 01, 17 and 19. The screen reports 0.34%, 0.27% and 6.58%. In each epoch the independent line sampler dropped 98, 49 and 425 off-screen samples respectively. Union Square 06 accounts for the fourth comparison mentioned above. It lost only 13 in-frame samples per epoch to the conservative caption or border exclusion. None of its polygon area was clipped.
* Both altered failure screenshots retain four blank panels and a retry action. Union Square's longer warning moved the failure dialog upward. Both 320 px captures show the new overlap text starting at the bottom of the initial viewport. Reading the full text requires scrolling. These static images alone cannot verify that interaction.
