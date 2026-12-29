# Doubleday Lane · BK1061 negative evidence

**Withhold 22 full-height renderings in the dated comparison.** Nine current footprints cover the playing field in 1996 and again in the 2001–02 composite. Four others cover exposed work in 2006. These are three survey-specific decisions. Keep the original registers, allow inspection of conflicting footprints and leave the construction dates unresolved. No 2008 exclusion is supported here. This check grants no historical or release approval.

## Which candidates conflict

The numbers below are NYC `doitt_id` values in the **current** BK1061 response only. The percentage is the share of that footprint inside the manually traced screening area. The centers are image pixels in the crop defined below. I checked the outlines against the original 256 px aerials and then the larger NYC mosaics. Changing zoom repeats the same imagery and cannot supply an independent flight.

| Key | DOITT ID | BIN | Center x, y | Withhold full height | Inside | Visual reason |
|---|---:|---:|---|---|---:|---|
| A | 1064223 | 3391511 | 317.4, 169.6 | 1996 and 2001–02 | 100% | Grass east of the upper diamond. |
| B | 1013162 | 3391512 | 233.9, 153.4 | 1996 and 2001–02 | 100% | Lower end of the upper diamond and adjoining grass. |
| C | 1096057 | 3391513 | 554.3, 408.5 | 1996 and 2001–02 | 98.5% | Grass immediately north of the diagonal perimeter road. |
| D | 1075625 | 3391514 | 571.4, 318.5 | 1996 and 2001–02 | 100% | Open strip south of the eastern diamond. |
| E | 1055298 | 3391515 | 601.2, 232.3 | 1996 and 2001–02 | 100% | East end crosses the cropped diamond. |
| F | 1089419 | 3391516 | 161.4, 283.0 | 1996 and 2001–02 | 100% | Grass just inside the southwest bend. |
| G | 1084419 | 3391517 | 282.5, 297.7 | 1996 and 2001–02 | 100% | Field strip west of the southern diamond. |
| H | 1040313 | 3391518 | 394.5, 345.9 | 1996 and 2001–02 | 100% | Long axis cuts across the southern infield. |
| I | 1063488 | 3391519 | 95.9, 414.7 | 2006 | 100% | Small white divided pad among bare earth and tracks. |
| J | 1011551 | 3391520 | 186.6, 460.0 | 2006 | 100% | Two open grid sections and a central gap. |
| K | 1019746 | 3391521 | 298.1, 487.5 | 2006 | 100% | Paired rectangular strips with exposed internal divisions. |
| L | 1106847 | 3391522 | 418.0, 489.4 | 2006 | 99.9% | Offset grids and exposed soil at the eastern end. |
| M | 1086596 | 3406402 | 459.7, 207.0 | 1996 and 2001–02 | 100% | Open ground between two northern infields. |

## Limits on extending the decision

* **1951** shows a different layout, including dark roofs, paths and bright spaces under these overlays. Do not extend the field decision backward. The shared 1931 label is a [parcel-level warning](CITY_BK1061.md). NYC address points support the Doubleday Lane identification for C, D, E and M. The DOB extracts do not date them.
* **1996 and 2001–02 south of the road** show four long parallel roofs. The retired shapes follow these roofs more closely than the later arc. The union of retired records ending in 2004 intersects **30.2% of I** (740378), **31.9% of J** (424464), **42.2% of K** (285176 and 602775) and **26.7% of L** (560949 and 805846). These percentages describe polygon overlap, not roof identification. Flag the competing forms separately. Do not call the strip empty or accept either register’s date.
* **2006** shows dark roof forms and paths in the nine field positions. The southern four show what could be early construction, so retain the plan as an explicitly tentative comparison. Do not infer elevations from pads.
* **2008** shows roofs in all thirteen positions, including a curved southern row below an elongated loop. The 2024 comparison has a similar arrangement. Neither establishes completion, height or continuity.

## Reproduce the screening

Use the [staged inputs](CITY_FIELD_REPLAY.md) and [original comparison](CITY_CROSSCHECK.md). The BK1061 source window is zoom 16, column 19291, row 24665. Use the NYC [tile service directory](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services?f=pjson) and the layer names in [frame-sources.json](../../research/citywide/frame-sources.json). For each layer, the paths are `{layer}/MapServer/tile/18/{row}/{column}`. In order, use rows 98662 and 98663, each west to east across columns 77165–77167. Hash the six concatenated original response bodies in this order. Keep source copies private under the [survey terms](CITY_INTERVENING.md).

| Mosaic | SHA-256 of the six responses |
|---|---|
| 1951 | `30a9d38dec046f688c1aae0f882fb2395cec320afb32ee34c02568cd287ffc70` |
| 1996 | `1de123944b8b325caa8e0d75d3a975b3a5cc683a234794d8caa3f28b79f882b7` |
| 2001–02 | `29d4d4af6211925c151e3986aae44204f71ba7ce097336e69aad7000d05c60bc` |
| 2006 | `486054c48ce3ee30bd675584d809ccefc84f752cf2eb15d3b20bff1ab9f39d2e` |
| 2008 | `80d2ffbf003870cb90456dcc88c605b0890b24248be146639e15ab8c2a15e8fc` |
| 2024 | `49cb0bae2c1cfaf8d2e84382cce6350dd95a7b2acac995164762e13ded08b1e6` |

Assemble the 3 × 2 mosaic, trim 112 px at left and add 48 transparent px above. This produces a 656 × 560 north-up crop. The top padding is outside the evidence. The two masks trace the field and the southern work zone separately. Their closest included centroids are 23.4 and 31.0 pixels inside the respective edges. These margins test sensitivity to the sketch, without estimating photogrammetric accuracy.

```bash
python3 - /tmp/codex-swift/nyc-revisit/all/payload.json <<'PY'
import hashlib, json, pathlib, sys
from shapely import Polygon, union_all
from shapely.affinity import affine_transform
a = json.loads(pathlib.Path(sys.argv[1]).read_bytes())["BK1061"]
raw = json.dumps([a[k] for k in ("roofs","frames","outline","note")],
                 ensure_ascii=False, separators=(",",":")).encode()
assert hashlib.sha256(raw).hexdigest() == "1309a4e42eb2f310d16ef7df1dcdc9cc2b793fd279a1b2e0a4b001d1e047be56"
def geom(r):
    g = union_all([Polygon(p[0], p[1:]) for p in r[3]])
    return affine_transform(g, [.1024, 0, 0, .1024, -368, -464])
old = union_all([geom(r) for r in a["roofs"] if r[7] and r[6] == 2004])
field = Polygon([(158,50),(235,62),(468,122),(655,171),(655,460),(485,414),(303,365),(95,308)])
work = Polygon([(4,385),(108,329),(230,333),(338,357),(472,444),(470,515),(263,537),(4,468)])
for label, mask in [("field",field), ("work",work)]:
    for r in a["roofs"]:
        q = geom(r)
        if not r[7] and mask.contains(q.centroid):
            print(label, r[0], r[1], *(round(v,1) for v in
                  (q.centroid.x, q.centroid.y, 100*q.intersection(mask).area/q.area,
                   100*q.intersection(old).area/q.area, q.centroid.distance(mask.boundary))))
PY
```

This lists all current centroids inside each mask. The output after the IDs gives x, y, percent inside, percent overlap with retired shapes and edge distance in pixels. Repeat the visual comparison before reusing a result with another source version.
