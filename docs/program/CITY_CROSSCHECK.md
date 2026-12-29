# Independent check of nine southern windows

I compared all seven dates on nine built viewer sheets against the staged records. Each row shows a north-up aerial, a plan over the same pixels and an oblique rendering. A footprint can appear on the plan without a usable height. The date filter uses reported years, so a visible volume can still be wrong. All historical questions remain open. Public export remains held.

| Window | Finding and next check |
|---|---|
| BK1501 · Gravesend | The [corrected 2024 reading](../../research/citywide/scenes-south.txt) distinguishes two pale roof groups. Only the northern group rises (1078775, 12.80 m). The three southern polygons 1289616–1289618 lack usable heights. Exclude the 87 missing pixels on rows 52–53 in 1951 and the separate bright 1924 seam. |
| BK1061 · Fort Hamilton | In 1996 and 2001–02 the model places blocks across playing fields and tan diamonds. Twelve selected southeastern records share a 1931 start, including 1013162 and 1064223. Part of the southern arc crosses bare ground in 2006. The arc follows visible roofs more closely in 2008. Check dated base plans before assigning construction years. |
| BK1401 · Flatbush | In 1924 a broad western cap (961869, 24.12 m, reported start 1920) crosses apparently open ground. The adjoining orange polygon 555403 has no usable height and remains plan-only through 2006. Its reported 2008 end excludes it from that year's candidates. Check a dated site plan for both shapes. |
| MN0661 · United Nations | In 1951 a waterfront shadow and adjoining slab appear without a matching tower in 3D. The 156.26 m record 648128 starts in 1952, explaining its exclusion. Compare the exposure date with construction photographs before using the shadow. |
| BK0261 · Brooklyn Navy Yard | In 1996 and 2001–02 there are 84 outlines and 76 volumes. The eight retired outlines lacking heights include 402181 and 789472 across northern roof strips. Check original building sections before attempting to fill this gap. |
| MN1191 · Randall’s Island | The opaque white 2001–02 frame is hidden. It cannot establish field use or an intervening change. The white rectangle in the southwest in 2006 is localized and should be checked separately. |
| BK0703 · Sunset Park | The curved track fan remains flat beside a long raised strip in 1996 and 2008. Verify track elevation against dated rail profiles. |
| BK5691 · Floyd Bennett Field | Bright rectangular sections alternate along a corridor in 2024. No footprints or volumes resolve their use or relief. |
| BK1893 · Canarsie Park & Pier | Two pale parallel crossings approach the water in 2024. An empty volume layer cannot establish clearance. Seek bridge sections before modeling clearance. |

## Replay locally

Use the staged `all/payload.json` and private `compare/CODE.jpg` sheets. Rows run from 1924 through 1951, 1996, 2001–02, 2006, 2008 and 2024. The following offline check prints candidate and volume counts, source IDs and any missing heights. Replace the two local paths with the staged locations.

```sh
python3 - /tmp/codex-swift/nyc-revisit/all/payload.json /tmp/codex-swift/nyc-triples/compare <<'PY'
import json, pathlib, sys
data = json.loads(pathlib.Path(sys.argv[1]).read_bytes())
fort = set("1011551 1019746 1084419 1089419 1013162 1064223 1086596 1055298 1075625 1040313 1096057 1106847".split())
focus = fort | set("1078775 1289616 1289617 1289618 961869 555403 648128 402181 789472".split())
for code in "BK1501 BK1061 BK1401 MN0661 BK0261 MN1191 BK0703 BK5691 BK1893".split():
    a = data[code]
    sheet = pathlib.Path(sys.argv[2]) / (code + ".jpg")
    assert sheet.is_file(), sheet
    print(sheet)
    if code == "BK1061":
        assert {r[0] for r in a["roofs"] if not r[7] and r[5] == 1931} >= fort
    for key in sorted(a["frames"]):
        y = int(key)
        end = 2002 if y == 2001 else y
        rows = [r for r in a["roofs"] if r[5] and r[5] < y
                and ((r[6] or 0) > end if r[7] else not r[6])]
        missing = [r[0] for r in rows if not r[2]]
        print(y, len(rows), len(rows) - len(missing), missing)
    for r in a["roofs"]:
        if r[0] in focus:
            print("ID, BIN, metres, start, end, retired", *r[:3], *r[5:8])
PY
```

IDs are NYC `doitt_id` values. Each window stores its exact [current](https://data.cityofnewyork.us/d/5zhs-2jue) and [retired](https://data.cityofnewyork.us/d/ipkp-snf6) queries under `url` and `retired_url`. The sibling `all/manifest.json` records [aerial tile service](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/) URLs and checksums. See the [input audit](CITY_INPUT_QA.md), [coverage exclusions](CITY_PRIORITY.md) and [viewer date logic](../../viewer/city-compare.js) for limits.
