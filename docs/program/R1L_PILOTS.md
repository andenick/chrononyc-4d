# R1L · Reading the Arch from both sides

**Two Brooklyn prints qualify for private comparison. The height test improves the placement of the two southern groups. Neither camera is solved. No school or Charlotte Gardens street image cleared both identity and rights checks. Historical acceptance remains at zero.**

## Decision register

| Case | Question | Evidence | Finding | Competing explanation | Decision | Limit | Next check |
|---|---|---|---|---|---|---|---|
| BK · publication | Both faces in 1905? | Nelson n2, n41, n43 | Both views appear in the same issue | Earlier photographs could have been reused | Use 1905 as publication year | Exposure dates unknown | Dated negatives and publisher records |
| BK · south | Are the groups low? | n41, LP-0821, study GLB | Both rest well up the piers | Projection increases apparent height | Offer raised version for comparison | No measured heights | Original section through pedestal |
| BK · north | Is there a second pair? | n43 and LP-0821 | Empty supports on near face | Rear objects can appear through the arch | Keep north empty | Current north supports too low | Check measured elevations independently |
| BK · roof | Are the horses oriented correctly? | n41, n43 | Strong asymmetry from southwest | Lens, occlusion, pose and simplified forms | Retain orientation as disputed | No survey direction | Find side elevation with north arrow |
| BK · plaza | Can the basin and a streetcar date service? | n43 and separate n30 card | Old basin and possible vehicle | Motion, printing and neighboring panels | Withhold service and track geometry | No legible route | Timetable with dated route plan |
| BX · identity | Which P.S. 61? | Wells vol. 3 and X061 | Several older accounts point to a different address | School numbers recur | Require street match | No date of renumbering established | School board site acquisition file |
| BX · image | Does a 1922 city report show this school? | LOC report spread review | Other sites and type plans | Construction period overlaps | Reject those references | No catalog of every picture searched | Dated Crotona Park East exterior |
| BX · street | Can a presidential visit illustrate this block? | Carter itinerary and catalog leads | Planned stop, exact sightline unknown | Adjacent sites | Do not attach people or doors to BINs | No household-free matched view | Dated street survey with identifiable intersections |

### Sources and rights

The [search design](../../research/r1/twelfth/pilots/design.json) preceded inspection of the new street viewer. See the [log of 90 requests](../../research/r1/twelfth/pilots/receipts.json) with URLs, UTC, result and per-body SHA-256. There are 68 saved responses and 22 gaps including ten initial proxy errors, missing pages and one local size stop before a successful retry. A response can be a search shell. The log gives permission to export nothing publicly.

[Views of Brooklyn](https://archive.org/metadata/viewsofbrooklyn00lhne), L. H. Nelson Co., Portland, Maine, 1905. Columbia University Libraries, Avery Classics AV00077470, Seymour Durst collection, digitization sponsored by The Durst Organization, via Internet Archive. The [printed copyright notice on scan n2](https://archive.org/download/viewsofbrooklyn00lhne/page/n2.jpg) and item metadata agree. The U.S. term for this edition has expired under the [Copyright Office duration guidance](https://www.copyright.gov/circs/circ15a.pdf). [Columbia's research and reproduction statement](https://library.columbia.edu/services/digitization/publication-reproduction.html) ordinarily sets no publication conditions for scholarship and leaves rights verification to the user. The Archive terms responses did not provide a usable rights grant. The evidence for these specific prints is their U.S. publication. Keep any commercial, foreign or public use under separate review.

[Two untouched JPEGs](../../research/r1/twelfth/pilots/plates.json) total 1,219,857 bytes. The private app can rotate and zoom them for inspection. No image bytes are in this research directory.

* [n41, Geo. P. Hall & Son](https://archive.org/download/viewsofbrooklyn00lhne/page/n41.jpg). Rotate clockwise 90°. A decorated face, a return wall on the left and paired high sculptural groups favor a southwest eye. Low chained posts, deep soffit coffers, a dark base and rich relief are legible. The darker right edge could include exposure or reproduction effects. The horses project to the right of Victory. This raises a question about the model's negative-local-z horse placement without resolving its direction.
* [n43, main entrance](https://archive.org/download/viewsofbrooklyn00lhne/page/n43.jpg). The camera looks across a reflecting basin. Two tall, unoccupied supports flank the opening. A dark shape in the opening continues the view beyond. The basin predates the current fountain. Possible transport at left lacks a reliable route identifier. The nearby n42 tower, n37 club and n44 entrance are distinct subjects. The separate [illustrated card, n30](https://archive.org/download/coneyislandbrook00durs/page/n30.jpg) juxtaposes a Brighton Line structure with a view along Eastern Parkway. The upper image cannot document a structure at the Arch. Withhold the card because its issue date lacks equivalent confirmation.
* [LP-0821, p. 1](https://s-media.nyc.gov/agencies/lpc/lp/0821.pdf) independently places the groups on the south, identifies unused north pedestals, light granite and a polished dark granite base, recessed coffers, engaged columns and medallions. The 35 × 50 ft opening constrains the study. The model's limestone material name, flat vault strips and simple capital blocks still need review. Teal and ochre are display conventions.

### Image profiles and reversible study

[Manual readings](../../research/r1/twelfth/pilots/trace.json) use upright full-page coordinates and local reading radii. Read the apex on the opening itself. The near southwest spring is obscured, so exclude its inferred value. At each foot x, linearly interpolate the roof edge between the two stone corners. Divide each vertical rise from the foot by the local rise to that edge. For central points interpolate both foot and roof lines at the point's own x. Forward offsets, parallax, plate distortion and occlusion exceed the point-reading error in places. These [profiles](../../research/r1/twelfth/pilots/comparison.json) were calculated before viewing the rendered candidate. The variant design already used both prints. This is a development comparison without independent validation.

| Relative to stone roof | South n41 | North n43 | Original GLB | Alternate |
|---|---:|---:|---:|---:|
| Group base or empty support top, left / right | .479 / .485 | .419 / .414 | .153 | .420 south, .153 north |
| Group top, left / right | .738 / .762 | Empty | .483 | .695 |
| Passage apex | .662 | .642 | .646 | .646 |
| Crown tip | 1.257 | 1.427 | 1.254 | 1.254 |

The large crown difference across the prints warns against a metric interpretation. The original group tops are about level with the printed bases in this test. The alternate places the base at the inferred spring of a semicircular opening, 9.906 m, with tops at a trial 16.4 m below the main cornice. The original range is 3.6–11.4 m. Both use a provisional 23.6 m top stone edge. These choices leave uncertainty about the roof datum and all support dimensions.

[The alternate builder](../../research/r1/twelfth/pilots/variant.py) first reproduces the private 1901 GLB byte for byte, then substitutes the support experiment only during a single process-local call. The first implementation broke a prefix preservation check through primitive ordering. Appending 22 schematic blocks last restored the existing granite buffers as exact prefixes. Four southern bronze boxes change height and confidence, with all 80 affected positions retaining x and z. Empty north supports, roof and vault stay unchanged. The [receipt](../../research/r1/twelfth/pilots/variant.json) records 972 → 1,192 triangles, zero nonzero window alpha values, no historical approval and no public flag. The alternate is explicitly labeled for comparison from 1905 onward. June 15 is a viewer date only.

### Render challenge

I checked the four paired 1905 JPGs at full size in each candidate. B launcher SHA-256 was `4975077a0664529cc16d838821657bb19b54f19eabd2960fa3e54c0a2e3517bf`. From the southwest the opening appeared closed and roof figures almost disappeared behind the parapet. The north eye looked distinctly across the structure. A broader diagnostic pass over B's 18 Bronx and 32 Brooklyn JPGs showed the 1924 residential hold, 1941 Library and 1892 Arch date gates, close wall views in original tests and a useful school roof silhouette in the tilted view. These date gates conceal study geometry and cannot demonstrate an empty site on the preceding day.

C launcher SHA-256 was `e27561574d04b41b667620dc943b2735906d71660b64347734f12c068d62ef40`. Its eyes in east, north and height coordinates are (−143, −122, 1.65) and (−130, 33, 1.65), aimed at (−118.806, −55.94, 13.5). The southwest view now shows sky through the passage and distinct teal rooftop masses. The raised bases and group tops are easier to compare with n41. The print still shows a stronger return wall and a more prominent crown. The axial north view reproduces the open passage and bare front pedestals, though the low model bases remain conspicuous. The north toggle cannot demonstrate the change on the far side.

To repeat, under each private capture root compare `eastern_pkwy/3347227-1905-06-15-{archive,reverse}.png` with its corresponding `-revision.png`. Count pixels with any RGB difference at 960 × 640. B changed 40,753 southwest and 29 north. C changed 22,042 southwest and **zero north**, consistent with full occlusion. For C southwest, select G − R > 20 and R < 100 using signed RGB. Separate the top 31% as roof and split the rest at x 480. Occupied rows inclusive change from 322–443 to 247–344 near and 342–447 to 276–361 far. Roof rows remain 119–167. These numbers test visibility, not correspondence.

### Bronx exclusions

[Wells, The Bronx and its People, vol. 3, 1927](https://archive.org/download/bronxitspeoplehi03well/bronxitspeoplehi03well_djvu.txt) gives a strong negative identification. In the saved OCR, lines 4728–29 refer to a former No. 61 later called No. 2. Lines 20048–49, 21415–16, 37881–82 and 41480–81 independently repeat Third Avenue and 169th Street within the same volume. One account precedes 1890. These references cannot date the building at [1550 Crotona Park East](https://www.schools.nyc.gov/schools/X061). [Inspection 3400](https://survey.nycsca.org/bcas/enc_rpts/X061_M.pdf) confirms that address in 2026. Its references to rooftop rooms justify checking rooftop projections separately. The 1921 versus 1922 discrepancy in [R1H](R1H_PILOTS.md) stays open. Do not redistribute city survey photos.

I reviewed a contact sheet of all 108 PDF pages of [the city's 1922 construction and maintenance report](https://tile.loc.gov/storage-services/public/gdcmassbookdig/reportonconstruc00newy/reportonconstruc00newy.pdf) and enlarged captions on PDF pages 6, 32, 34, 37 and 68. They identify George Washington High School, P.S. 179, a Manhattan P.S. 72 annex site, Manhattan Trade School for Girls and Thomas Jefferson High School in Brooklyn. Generic type drawings are insufficient to verify X061. The 1977 [Carter stop](R1B_BX_BK.md) and [HUD illustrative house records](R1C_BX.md) fail the sightline or lot test. Keep unverified historical street media out of both Bronx cards.

### Offline replay

Use the saved cache and a new private output path. From repository root, with the project environment active, run

```sh
P=research/r1/twelfth/pilots
S=/workspace/scratch/r1l-pilots
base=/workspace/scratch/r1k/e/pack/review/studies/bldg_bk_gap_arch_1892-1901.glb
temp=$(mktemp -d -p "$S")
export PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
python "$P/variant.py" "$base" "$temp/study.glb" | diff "$P/variant.json" -
python "$P/check.py" "$S" "$base" "$temp/study.glb" | diff "$P/comparison.json" -
```

Both comparisons returned clean. The check verifies saved response bytes, both upright reading frames, the GLB hashes, geometry limits and the profile calculations. Rights, visibility and identifications require human review.
