# R1N independent check of dates and building outlines

**Private diagnostic.** Eight locations across the four study areas, 112 aerial comparisons and 272 model dates per build. These are reused observations. This check tests record identity, image transfer and software behavior. It cannot establish ground registration, exact historical conditions, occupancy, community consent or round acceptance.

## Method

I froze the [challenge](../../research/r1/fourteenth/independent/design.json) before inspecting the new crops or the proposed intervals. The controls include the paired site, the nearest distinct point inside a neighboring building, all thirteen wrong years per frame, four signed four-pixel translations and an actual neighboring WebP substituted for a requested image. The first offline check stopped when evidence was missing. It now requires the receipts. The [second protocol](../../research/r1/fourteenth/independent/revision.json) describes the proposed changes after testing A.

- The source is the private R1M C scene, baseline commit `cefbd378`. I selected the current row by BIN and kind, then looked for earlier rows both by BIN and by spatial overlap. Each current outline has a witness point inside and a separate neighboring point outside. Evidence includes [exact IDs, intervals, overlaps, screen positions and negative controls](../../research/r1/fourteenth/independent/identity.json).
- I converted each scene through its declared extent and CRS to longitude and latitude and independently calculated continuous zoom-18 pixel coordinates. An exhaustive scan of every scene polygon reproduced the 198 in-frame record instances across eight windows, with 2,146 coordinate pairs including damage masks. Maximum displacement to staged vertices was **0.000689 native pixel** rounded upward. This tests arithmetic and provenance, including cropping. It provides no independent survey tie.
- For each supplied mosaic I checked catalog owner, public flag, service title, item, URL and terms indicator. I validated all 392 cached XYZ file digests and expected pixel ownership by integer division and remainder. All 22,020,096 decoded PNG channel values matched the native tiles. The catalog covers 1924, 1951, 1996, 2001–02 and even years from 2006 through 2024. No 2004 imagery entered the check. A mosaic period does not specify the exposure date of a pixel.
- The eight compressed WebP sheets total 2,589,822 bytes. All 112 cells were closer to their own source than to every other year in the same crop and the paired site at the same date. Mean absolute channel difference was 1.916 out of 255, highest frame mean 2.571, highest frame 99th percentile 9 and worst single channel 35. Nearest incorrect year and paired site means were at least 19.38 and 38.13 respectively. In the common 248 × 248 interior all 448 four-pixel translations increased error by at least 10.09. This rules out these specific mix-ups. It cannot rule out shared georeferencing errors.
- In Chromium I checked June 15 of 1924, 1951, 1994 and **every year 1996 through 2026**. I compared selected UID, phase, 3D action eligibility and plan pixels to an independent Python interpretation of the source rows and preexisting holds. Every eighth pixel in each axis was sampled, omitting pixels within four canvas pixels of any outline. I also compared each 512 × 512 comparison buffer with a separately decoded and interpolated WebP cell, including reversed dates, pinning and the modern overlay for 2024. The two 2001–02 date choices are distinct model queries against one composite image.

## Direct observations

I inspected all 112 native-resolution frames in eight site sheets with a separate contemporary outline key. Map north is up. Neighbor and former-shape markers are diagnostic. Apparent displacement may reflect relief, camera position, shadows or mosaicking. Dates below are comparison opportunities only.

| BIN | Baseline June 15 eligibility | What is visible and what remains unresolved |
|---|---|---|
| 2126638 | Current from 2022 | At Stebbins, parked objects in 1996 and 2001–02 and stripes through 2020 give way to a gray slab-like top and contrasting edge strips in 2022. A bright long roof with raised details appears in 2024. The older low structure cannot justify the present volume. |
| 2124572 | Current from 2003 | At Minford the 1924 vertical defect occupies x = 161–174 and overlaps 25.74 native px² of today's outline. The 1951 row is blurred. Green in 2001–02, divided surfaces in 2006, connected dark cover by 2008 and pale surfaces in 2014 cannot resolve the enlargement year. Neighbor 2124436 shares name, lot and start in the source. Test it independently. |
| 3395389 | Current from 2006 | Parking visible in 1996 and 2001–02. A dark center in 2006 and irregular south edge in 2008 precede a clearer stepped roof in 2010. The full modeled height at the south shoulder remains doubtful. |
| 3349056 | Current from 2003 | Pale rectangular surfaces flank a dark area with a small bright square in 2001–02. A small tan-centered top is clearer from 2006. No observation establishes the 2003 proxy or a final height in that year. |
| 1084306 | Former 1994–2018, current from 2022 | A court-colored area behind low frontage persists through 2018. The center changes in 2020 and a taller-looking striped roof appears by 2022. The former polygon overlaps the current by 952.97 m². Another former footprint at adjacent 1085790 overlaps by 14.32 m². The 1994 former selection remains uncertain. No same-BIN selection in 2019–21. |
| 1087833 | Current from 2007 | Dark roofs in 1996 and 2001–02, exposed earth-colored strips in 2006, a long pale cover in 2008. Earlier 1009398 overlaps by 348.46 m² with no reliable start. Absence of a selected polygon does not establish clearance. |
| 4542385 | Current from 2013 | The longer southern part of the Queens pair has distinct smaller forms in 2008, a brown open-looking surface in 2010 and a long pale roof by 2012. Its neighboring certificate must stay with 4538214. |
| 4538214 | Current from 2013 | The shorter northern part shares apparent roof continuity and the same source flights. The two crops are shifted by 31 columns and 52 rows. One continuous tone cannot establish common construction, parcel boundaries or an internal wall. |

For the documentary evidence and dated survey tests, see the [pilot](R1N_PILOTS.md) and [Manhattan and Queens](R1N_ATLAS.md) reports. Such evidence was reviewed after the source-image inspection.

## Browser observations

The Chromium 156 loopback runs used 1440 × 900 desktop and a 390 × 844 emulated touch viewport at 2× density. The browser could request only the local static files. There were no recorded page or console errors, including the deliberate wrong-image test. Hashes below identify the compact index. Full hashes, display values, counts and per-site errors are in [the receipts](../../research/r1/fourteenth/independent/). Both compact builds had identical source scene and WebP digests.

| Test | A · be308f10 | B · a8343679 |
|---|---:|---:|
| June 15 selections consistent with respective policy | 272/272 | 272/272 |
| Enabled subject selections | 151 | 135 |
| Interior grid samples matching expected fill | 972,502 | 972,502 |
| Background / other building | 705,445 / 238,575 | 710,116 / 237,409 |
| Current / former selected fill | 22,458 / 6,024 | 18,953 / 6,024 |
| Comparison images with correct label and unmasked mean error below 1/255 | 112/112 | 112/112 |
| Wrong image rejected, all canvases cleared and retry restored correct UID | Yes | Yes |
| Retry visible in initial mobile viewport | No | Yes |

The new policy removed exactly 16 subject dates. It withholds 2124572 for 2003–13, 3395389 for 2006–09 and 2126638 for 2022. The adjacent 2124436 also loses 11 dates in the Minford plan. That accounts for all 1,166 lost neighboring fill samples. All 3,505 lost current-fill samples were expected. The original rows remain unchanged. A start in 2023 at Stebbins is a provisional model start between two image observations. The first clear completed-looking comparison frame remains 2024.

Unmasked comparison buffers differed from independent interpolation by at most 0.514 mean levels per channel. Minford 1924 reached 3.478 when the expected red defect band was included. In both builds every 2024 comparison became pixel-identical to its reference after pinning, with and without the guide. Changed pixels above the 32-level threshold from the dashed stroke and shadow lay within 1.85 native pixels of the projected line. This tolerates stroke width and shadow. The subpixel geometry check above uses vertices, independent of the rasterized stroke.

The touch trial sent the genuine 4542385 file in response to a 4538214 request. The failed state cleared all 17 canvases, removed selection and disabled 3D. After recovery it returned to 4538214. Rapid 4542385 → 4538214 → 4542385 ended at the intended UID. The plan itself does not support spatial picking. A tap over the other Queens building left the selected UID unchanged. With the composite image open, selecting model year 2002 disabled linked dating and retained the composite. Reversing reference and comparison worked. The two 3D jumps selected 4542385 in 2024 and the former 1084306 in 1994 after changing area. Both used the visibly labeled 2024 aerial base. The revised angle leaves part of the former mass occluded by taller foreground blocks. Neither role proves that a roof existed in June 1994.

I reviewed B's opening frames at all eight sites, mobile opening, error, reversed controls and two 3D views against A's measured state and mobile captures. No horizontal overflow appeared. The 19 px checkbox graphics sit in enclosing text labels. Users need vertical scrolling on this phone, which can move the upper status out of sight while controls remain visible. No physical phone, screen-reader or cross-engine claim follows.

## Decision log

| ID | Site | Challenge | Predicted | A observed | B observed | Decision | Remaining risk |
|---|---|---|---|---|---|---|---|
| N1 | Minford | 1924 scan break | No clean comparison at east edge | Red band | Red band | Keep mask | No earlier date from overlap |
| N2 | Minford | Shared label and lot | Separate two rows | Both active in 2003 | Both held until 2014 | Retain IDs | Enlargement job only assigned to one |
| N3 | Stebbins | 2022 roof | Transitional | Finished proxy visible | Held | Review 2024 image | 2023 estimate |
| N4 | Brooklyn | Shadow and south end | Stable comparison by 2010 | Active in 2006 | Held until 2010 | Keep hold | Shoulder still overmodeled |
| N5 | East 14 | Reused BIN | Distinct former UID | Correct, partly hidden | Correct, partly hidden | Keep warning | 1994 start contested |
| N6 | Queens | Wrong neighboring image | No stale display | Cleared, retry below fold | Cleared, retry visible | Retain hash check | Mobile scroll still needed |
| N7 | Queens | Identifier wording | Distinguish lot from BBL | Ten digits labeled Lot | Labeled BBL | Retain B | Address and certificate conflict |
| N8 | Four areas | Unsampled years | Only prescribed changes | 151 active | 135 active | Preserve gaps | No occupancy inference |

## Replay

From the repository root, the first Python command checks the committed numerical receipts alone. Full replay additionally needs the named private caches, locally installed Python dependencies, Playwright and Chromium. It does not fetch data. Use a fresh output directory outside the repository. The final check expects the two exact compact index hashes. For another build, compare new evidence separately.

```bash
set -e
d=research/r1/fourteenth/independent
p=.venv/bin/python
"$p" -B "$d/check.py"
s=/workspace/scratch
k=$s/r1m/c/pack
o=$s/r1n-independent/replay
mkdir -p "$o"
"$p" -B "$d/identity.py" "$k" "$o"
"$p" -B "$d/native.py" "$k" "$s/r1n" "$s/r1b/epochs/catalog" "$o"
"$p" -B "$d/atlas.py" "$s/r1n" "$o"
for item in identity native webp; do
  cmp "$o/$item.json" "$d/$item.json"
done
for rev in a b; do
  app=$s/r1n/$rev/pack
  "$p" -B "$d/stage.py" "$app" "$k" "$o/$rev"
  "$p" -B "$d/view.py" "$app" "$k" "$o/$rev"
  "$p" -B "$d/touch.py" "$app" "$k" "$o/$rev"
  "$p" -B "$d/paint.py" "$app" "$k" "$o/$rev" "$rev"
done
"$p" -B "$d/check.py" "$o"
```

Private images for this review are in `/workspace/scratch/r1n-independent/{BIN}.png` and `/workspace/scratch/r1n-independent/{a,b}/`. No imagery, releases, Drive files or external communications are part of these receipts.

## C · Union Street camera review

I inspected the three full-size saved 2024 views of 937 Union Street, BIN 3349056. A's nearer pale block hides the bottom of the right orange wall. B looks nearly square onto one wall, with the roof visible but little depth information. C shows both orange walls to the street edge and the roof. It also places the plaza and Arch in the background, giving a clearer sense of location. A dark triangle at lower left remains beyond the aerial coverage. The saved record stays at 49.07 m and June 15, 2024 in the view. The change improves visibility of the model. It does not resolve the uncertain 2003 start, setbacks or height.

For a screen-space check I counted orange-like pixels in the same central window on each 1440 × 1024 JPEG. This fixed color threshold yields A 11,321, B 9,372 and C 14,866, a 58.6% increase from B. Perspective, shading and compression all affect the count. It does not measure a physical area or an unobscured fraction.

**Saved B → C audit.** The compact C index SHA-256 begins `c325b6cf`. I rehashed every listed frame in all three builds against its audit and compared the entire B and C case objects. All 256 saved date selections, 112 chronological rows and 16 additional composite or guide rows agreed. All 384 panel placements matched, including 128 plan placements and 256 aerial placements, with 163 distinct PNGs. Of the 180 saved B and C image files, 179 were byte-identical. Only `3349056-3d-2024.jpg` changed. This was a saved-output review. The independent B browser tests above were not rerun against C.

Reproduce against the existing private audit folders from the repository root.

```bash
.venv/bin/python -B - <<'PY'
from pathlib import Path
from hashlib import sha256
import json, cv2
root=Path('/workspace/scratch/r1n')
digest=lambda p:sha256(p.read_bytes()).hexdigest()
name='3349056-3d-2024.jpg'
audits=[]
for v in 'abc':
    src=root/v/'frames'
    a=json.loads((src/'audit.json').read_text())
    assert not a['errors'] and a['app']==digest(root/v/'pack/index.html')
    assert all(digest(src/k)==z for k,z in a['files'].items())
    audits.append(a)
    b,g,r=cv2.split(cv2.imread(str(src/name))[365:680,430:670].astype('int16'))
    print(v,a['app'],int(((r>125)&(r-g>75)&(g-b>20)).sum()))
b,c=audits[-2:]
assert b['cases']==c['cases'] and b['files'].keys()==c['files'].keys()
assert [n for n in c['files'] if c['files'][n]!=b['files'][n]]==[name]
all_rows=[r for t in c['cases'].values() for r in t['images']+[t['composite'],t['overlay']]]
assert len(all_rows)==128 and sum(len(t['dates']) for t in c['cases'].values())==256
panels=[p for row in all_rows for p in row['panels']]
assert len(panels)==384 and set(panels)=={p for p in c['files'] if p.endswith('.png')}
print(len(set(panels)),len(c['files']))
PY
```
