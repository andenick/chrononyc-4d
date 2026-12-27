# R1P · Which entrance and which opening?

**The school camera looks toward two secondary entrances. Brooklyn's first public inspection came over a year after administrative relocation began.** No view, registration, access route or public release gains approval. [Reserved tests](../../research/r1/sixteenth/pilots/expect.json) preceded review of the new render. Keep the original cameras alongside any supplemental [R1L eyes](../../research/r1/twelfth/independent/poses.json).

## V-BX-07 · BIN 2009865

I inspected three additional pages of [X061's architectural survey](https://survey.nycsca.org/bcas/enc_rpts/X061_A.pdf), inspected February 25, 2026. The roof diagram on p. 13 puts **north toward the bottom**. The main entrance is A on Crotona Park East. Two arrows marked HC Entrance flank the central projection on the opposite side, facing the yard and Boston Road beyond it. Charlotte Street borders L on the west. A view from (61, 8) toward (60, 57) therefore tests the rear and its recesses. Never transfer the principal entrance gates to its center. These annotations describe a contemporary plan. They do not establish a historical route or public access.

At a 5,400 px page height crop p. 13 at (2355,926), 932 × 630 using Poppler. In this crop I read the outer walls at x ≈187 and 650 and the projecting deck at 332 and 504. That is 37.1% width, with about ±1.2 percentage points for ±2 px picks alone. In R1O B the outline's tips 2–19 span 58.52 scene metres and points 9–10 span 21.14, or **36.1%**. These chords are approximate and the survey graphic lacks a calibrated scale. Its symmetry differs from the unequal side projections in the dossier. This supports a broad central projection only.

More consequentially the survey marks roof 1 with 5, deck 2 with 2 and area 3 with 3, and draws PH1, a chimney and three bulkheads. Read these as a warning of different levels, pending a dimensioned section. The 26.31 m scalar cannot justify a continuous level roof. The p. 3 westward roof photograph shows a stepped brick edge opposite a pale enclosure and snow. The p. 13 guard photograph shows mesh at L. The p. 14 illustration associates a window deficiency with E. These do not supply a complete bay count.

The p. 13 entry for insulated aluminum double-hung windows reports 10,000 square feet across all façades and explicitly documents installation in 2003. Pages 1–2 list full door replacement in 2008, east and west deck work in 2009 and new roofing, parapets, pavers and Exit 6 work grouped under 2023. [DOB](https://data.cityofnewyork.us/d/ic3t-wcy2) job 200542109 has a withdrawal flag despite 2002 permitting and a 2011 signoff. Reject its use as a precise window date. Masonry job 200830495, fully permitted August 23, 2005 and signed off September 7, 2006, fits the partial 2005 repair entry. [R1O's 1924 aerial](R1O_PILOTS.md) supports a stepped form but cannot resolve the 1921 versus 1922 year discrepancy or date the present details.

## V-BK-06 · BIN 3029665

A false positive for an entrance reference is the February 1908 *Architectural Record*, H. W. Frohne on the **projected** library, cited by [LP-1963](https://s-media.nyc.gov/agencies/lpc/lp/1963.pdf). I inspected Almirall's [p. 98 suggested plaza](https://archive.org/details/sim_architectural-record_1908-02_23_2/page/n19), [p. 104 paired floor plans](https://archive.org/details/sim_architectural-record_1908-02_23_2/page/n25) and [p. 106 elevations](https://archive.org/details/sim_architectural-record_1908-02_23_2/page/n27). The wedge, central approach and flanking streets are persuasive matches. Yet the last sheet shows a monumental colonnaded front under a dome. LPC p. 5 records reuse of foundations and structural piers with major stripping of masonry and upper steel. Test the curved front, shallow approach, twin pylons and recessed screen instead. Retain the [40 versus 50 ft discrepancy](R1H_PILOTS.md). No dome or projected plaza planting in 1941 or 1951.

An additional contemporary [May 1941 ALA Bulletin notice](https://archive.org/details/sim_american-library-assoc-ala-bulletin_1941-05_35_5), p. 333, “Workmen Invited,” names the Ingersoll Memorial as Brooklyn's central building and dates the dedication invitation to March 29. This corroborates the event schedule, without proving attendance. The [Library Journal volume index](https://archive.org/details/sim_library-journal_1941_66_index-contents) distinguishes opening p. 210 from dedication p. 360 and editorial p. 346. Issue bodies remain restricted. Possible shared publicity limits independence.

LPC places the start of administrative relocation in November 1939. Preserve the distinction between a withheld January 31 study, February 1 three-hour inspection, limited service February 3, dedication March 29 and September 17 inscription unveiling. The first two February events rely on the same period notice cited by LPC. The [1951 aerial](R1H_PILOTS.md) can test the curved front and pale approach with dark flanks. Exclude a 1959 flagpole attribution and modern beds. Rechecked job 301904580 documents plaza reconstruction with November 2006 permitting and May 2023 signoff. Neither endpoint dates all surface changes.

## Error and decision register

| Test | Assumption | Evidence | Alternative | Decision | Limit | Next check | State |
|---|---|---|---|---|---|---|---|
| BX orientation | Main entrance from yard | A vs paired arrows | Opposite frontage | Label yard | Current survey | Historic elevation | Hold |
| BX height | One cornice | Deck numbers, PH1 | Multiple levels | Flag extrusion | No section | Roof sections | Hold |
| BK plan | Dome at opening | Almirall vs LPC | Partial reuse | Exclude dome | Foundations persist | Completion plans | Rejected |
| BK dates | February construction | 1939 relocation | Public milestone | Retain filter caveat | No occupancy census | Trustees' minutes | Hold |

## Private replay

Run `python research/r1/sixteenth/pilots/check.py /workspace/scratch` with Poppler and retained inputs. [Receipts](../../research/r1/sixteenth/pilots/receipts.json) cover 54 requests including cached A2, two failed text requests replaced by public XML indices and six metadata-only issue checks. Keyword filters produced 11 legacy rows for seven distinct job-document pairs and four DOB NOW rows. Neither query is exhaustive. The script checks hashes, leaf numbers, index lines and source fields. Visual readings are manual. Only factual findings and locators travel here. The 1908 US edition predates the publication cutoff. Later texts, embedded imagery and survey illustrations remain outside the project. No rights clearance, publication, outreach or dataset transfer.

## Candidate B · Independent visual challenge

Launcher SHA-256 `896db744c404aa860e23f6ca899f0846a7092f4e993727b522ff11bf0db2136b`. Run `python research/r1/sixteenth/pilots/frames.py /workspace/scratch/r1p/b` with NumPy, SciPy and Pillow. A second argument naming an existing private scratch directory optionally writes contact sheets. I checked all 243 pose records against 729 PNGs by digest and decoded the object masks. I viewed contact sheets covering each distinct visible 27-view set, specific problem images at full 720 × 480, the two opening and two closing desktop screens, the six aerials and selected outline overlays. The original 225 shared A/B PNGs were byte-identical.

**Wide framing works. Original cameras still crop.** A mask contact means any target pixel reaches an image boundary. Blank withheld frames are excluded below. Minimum clearances are in pixels over 12 wide positions.

| Candidate | Ordinary orbit contacts / 12 | Wide contacts / 12 | Minimum wide clearance | Original eye pixels | Supplemental eye pixels |
|---|---:|---:|---:|---:|---:|
| BX pilot | 10 | 0 | 87 | 221605 | 170488 |
| BX 2017 stepped | 10 | 0 | 62 | 291839 | 188167 |
| BK pilot | 12 | 0 | 75 | 345600 | 172602 |
| BK 2017 stepped | 12 | 0 | 75 | 294579 | 170262 |

The object touches a boundary in all eight visible eye variants. Both original eyes face almost featureless surfaces. In Brooklyn the pilot covers every pixel of the original eye. The alternate street view exposes both pylons and horizontal step edges but trims the upper entrance. Its 2017 alternative substitutes a plain curved wall without enough entrance detail. Use wide 300° and 330° for the portal context. Do not score door dimensions or the cylinder on the pilot roof from the 1951 image.

**School entrance conflict.** The [pilot builder](../../src/chrononyc/hero_landmarks_lod3.py) assigns a central entrance pavilion and a dark rectangle. Reading the actual GLB positions gives x 56.967–63.367, northing 62.044–62.344 and height 0–5.2 m. Relative to the model center at northing 71.894 this is on the **yard side**, directly facing the test eye. The survey instead locates the main door on the opposite frontage and two secondary entrances off center. Suppress any claim of an authenticated central entry. Both tinted pilot images conceal this material distinction. The 2017 roof envelope cannot settle it.

At identical plan matrices, the BX pilot and stepped silhouettes overlap by only **41.74% intersection over union**. The pilot has a deep northern recess and short southern stub. The stepped roof has a long northern bar and deep central rear projection. Through x = 360, pilot extent runs from y = 199–293 inclusive against 153–342 in the stepped view. The 1924 photograph shows the long northern bar and a dark central area to the south. The modern outline overruns the dark patch onto light yard. The 1951 outline crosses the dense northern shadow. By 2024 the trace closely follows the outer silhouette, without resolving roof versus wall offset. The p. 13 plan and these observations challenge the pilot H shape more strongly than its width alone. Prefer the stepped roof as a **modern diagnostic only**.

BK plan overlap reaches **96.46%**, despite quite different roof equipment, center and stair presentation. The bright 1924 strip along Flatbush differs from the joined wings visible in 1951. The 1951 trace strays along the curved forecourt and cuts across the inner light arc. The modern perimeter is a better visual match in 2024. January 31 correctly withholds all 27 views. February 1, 1951 and 2017 pilot color sets are identical, as are the BX 1924, 2017 and 2026 sets. No body of visual evidence here establishes unaltered fabric. The UI's “opening date” is better described as **first public inspection**. February 3 and March 29 are documentary checks only, outside B's captures.

**Remaining surface defect.** At BX orbit 90° and 270° a thin background line crosses the base near y = 440. Four-connected exterior filling leaves 667 enclosed background pixels per image, still 194 each in wide views. The generator explicitly leaves the 3.6 m limestone base uncapped beneath inset brick. Inspect that ledge before using these masks as silhouettes. Smaller enclosed patches in the stepped studies peak at 10 px BX and 76 px BK in orbit 330°. A mask gap can also be a genuine opening between parts. No automatic filling, replacement, registration or historical promotion was applied.

## Candidate C · Independent school ledge check

**The [reserved overhead test](../../research/r1/sixteenth/camera/repair.json) fails literally.** The 2017 variant adds 592 previously empty plan pixels, each at 296.400 m camera depth or z = 3.600 m. These expose the ledge at the perimeter. Existing plan depths remain identical. Across 27 views no color, ID or depth changed on any of the 578,095 visible original upper samples at z ≥ 20.599 m, including parapets. All 867 prior B PNGs survived byte-for-byte in C.

I visually compared base strips in the 270°, 30° and 150° close views, wide 90° and 30°, and both ends of the plan. The dark cross-wall line at 270° becomes a pale narrow ledge. The four reserved 90° and 270° masks each lose **100%** of their enclosed background. Across all poses 6,582 of 6,602 enclosed pixels fill. Twenty scattered pixels persist at close 30°, 150°, 210°, 330° and wide 30°, 330°. Their rays intersect the level within 4.45 mm of a projected strip boundary in the box-coordinate test. Raster rounding is plausible. No entirely new gap appeared. Neither eye changed.

I inverted camera matrices at pixel centers using linear view depth. My first coordinate check wrongly used the camera center. Actual base vertices give center (60.167, 72.044), 15 cm farther north. Testing the union of the three generator boxes minus the inset brick union, the 7,174 newly occupied pixels miss z = 3.6 by at most 3.84 mm and exceed the strip bounds by at most 1.51 mm along a coordinate. Including 5,260 changed previously visible samples gives 5.62 mm and 2.63 mm respectively. These are rendering residuals only. Retain as an optional test with the changed plan disclosed. It repairs neither entrance orientation nor the larger outline conflict.

[Per-view receipts](../../research/r1/sixteenth/pilots/ledge.json) record launcher, sidecar digests and residual pixel locations. Replay with `python research/r1/sixteenth/pilots/ledge.py /workspace/scratch/r1p/c` beside the B cache. A second argument writes the JSON. The final C manifest reports no browser errors.
