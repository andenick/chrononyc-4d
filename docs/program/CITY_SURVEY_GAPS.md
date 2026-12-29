# When the 1924 aerial and candidate buildings disagree

**The 1924 comparison has two distinct gaps.** In Brownsville, two building outlines accompany a photograph filled with roofs. In South Ozone Park, 96 candidates include repeated rows over striped ground where individual roofs are difficult to see. An inventory count alone cannot distinguish these cases. No dates, footprints or heights were changed.

## What coverage measures

The 270 windows comprise 262 neighborhood samples, four pilots and four island details. Their extents differ and may overlap. A count is a number of records shown in a window, so summing it cannot produce a count of distinct New York buildings. The [six early sheets](../../research/citywide/early-sources.json) cover the entire inner crop at all 270 locations. Nine crops span two sheets, including Auburndale. [Registration checks](CITY_SURVEY_REGISTRATION.md) explain why full map coverage cannot establish local alignment.

In the [1924 layer](https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/Ortho_1924_Mosaic/MapServer), 269 windows have full opacity. One, QN8492, has no pixels and zero dated outlines. Keep it out of visual comparisons. Opacity still includes printed captions, white scan lines and shadows. The year identifies the layer. Obtain exposure metadata before assigning dates to specific features.

| Reader borough | Windows | Full opacity | Full with 0 volumes | Full with 1–10 volumes | Dated outlines | Volumes | Outlines reporting 1920 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bronx | 53 | 53 | 10 | 6 | 3,275 | 3,271 | 1,011 |
| Brooklyn | 70 | 70 | 12 | 5 | 14,465 | 14,444 | 4,512 |
| Manhattan | 39 | 39 | 3 | 3 | 6,382 | 6,354 | 839 |
| Queens | 83 | 82 | 26 | 8 | 7,478 | 7,452 | 4,188 |
| Staten Island | 25 | 25 | 11 | 0 | 1,346 | 1,342 | 422 |
| **All** | **270** | **269** | **62** | **22** | **32,946** | **32,863** | **10,972** |

I used ten or fewer volumes as a review priority. This catches 84 full-opacity windows, including parks, water and islands. At cutoffs of five and twenty, the counts become 70 and 102. No cutoff measures the percentage of roofs reconstructed. A total of 83 outlines across 50 windows lack a matching volume, including deliberately withheld geometry such as the Arch. Adding heights to those records alone cannot restore missing outlines.

## Six checks to do first

I inspected the wider map, central crop, aerial, plan and orbit for each site. All 13 distinct comparison JPEGs reviewed here matched the corresponding verified captures byte for byte. Reopen the reader using `#CODE/1924/plan/dated` and switch to orbit. The record numbers below are DOITT IDs for follow-up. Candidate years come from the register and remain unconfirmed.

| Site and 1924 outlines / volumes | Visual conflict | Independent next check |
| --- | --- | --- |
| QN1001 · South Ozone Park · 96 / 94 | The Brooklyn sheet has dots along the diagonal at right. In the photograph a long candidate strip farther west crosses pale field divisions. The pattern of roofs is unclear. | Check 1031358 and 1179094 near opposite ends of that strip against block-specific new-building filings and a dated fire insurance plate. Establish the street opening and house numbers before matching either footprint. |
| QN1101 · Auburndale · 68 / 68 | A diagonal meets the sheet join. Harlem supplies the northern 10,560 of 30,976 inner pixels and Brooklyn the remainder. Opposing rows at the west and south edges extend over field-like textures. | Start with 11371 in the west and 625499 in the south. Check the two sheet fragments separately against a Queens subdivision map and a second dated exposure. Verify built lots separately from the plotted road. |
| BK1602 · Brownsville · 2 / 2 | The mapped grid and photographed street rows are legible. Outlines 169191 and 831235 sit near opposite corners, leaving most of the central roofs flat. | Use the bright rectangular patch west of center to locate the adjoining blocks. Compare a pre-1925 block atlas with a later edition and trace lot changes into the retired register. |
| BK0261 · Brooklyn Navy Yard · 11 / 11 | The early sheet has a narrow dark strip beside the water. Wide parallel roof bands dominate the photo. Candidate shapes cluster at the southern edge. | Match the northwest basin corners to a dated Navy Yard facility plan. Compare numbered sheds against roof spans and separately check the later [retired outlines](CITY_CROSSCHECK.md). |
| BX1071 · Hart Island · 3 / 3 | A narrow mapped enclosure follows the island. The aerial has parallel pale roof-like strips in the north, while the three candidates sit at the southern edge. | Compare dated institutional site plans using the road fork and shore bends. Verify building outlines only and leave burial locations and identities outside this check. |
| charlotte_st · Charlotte Street · 6 / 6 | A bend crosses thin blue marks on the Harlem sheet. The aerial resolves rows inside the bend and to the southeast. Five candidates hug the southwest and one covers the larger block to the north. | Start from the street junction south of 484278. Compare a period block atlas and building filings before any individual roof placement. Follow the [community review packet](../ethics/SOUTH_BRONX_COMMUNITY_ARCHIVE_REVIEW_PACKET.md). |

## Why the year field needs a separate check

Of 32,946 outlines, 10,972 carry the single year 1920. I screened for windows with at least 50 outlines and at least 90% reporting 1920. Nine of 144 eligible windows meet both criteria. I checked the rendered strips for all nine. The threshold prioritizes inspection and has no automatic effect on a record.

| Site | 1920 / all outlines | What the photograph adds |
| --- | ---: | --- |
| QN1001 · South Ozone Park | 95 / 96 | A long strip crosses the field pattern described above. |
| QN1101 · Auburndale | 68 / 68 | The two edge rows need separate controls across the sheet join. |
| QN1002 · Ozone Park | 174 / 180 | Eastern roof rows are legible beside the diagonal. The large northwest field mostly stays clear. |
| QN1303 · Queens Village | 668 / 671 | Dense southern rows have visible repeated marks. Several northern strips cross much darker, less legible ground. |
| QN1305 · Laurelton | 111 / 111 | Bright washed-out patches interrupt the southeastern row comparison. |
| BK1702 · East Flatbush-Farragut | 484 / 528 | A near-continuous north–south strip spans mottled ground south of the main crossing. |
| BK1704 · East Flatbush-Remsen Village | 155 / 164 | Light roads separate dark strips. Several clusters of raised shapes lack clear individual roof edges. |
| BK1801 · Flatlands | 280 / 282 | Repeated southern marks contrast with pale ground under the narrow northern extension. A scan line limits the check. |
| BX0902 · Soundview-Clason Point | 140 / 146 | The eastern candidate row crosses contrasting rectangular plots. A vertical white line interrupts the western row. |

The same year occurs over both clear roofs and ambiguous surfaces. Confirm whether it records a specific building, a shared lot value or an estimate. Keep earlier survey symbols, plotted lots, visible roofs and recorded construction years as separate evidence.

## Reproduce the screen

Run from the checkout with `PH` set to the private directory containing the CSV and Phases HTML. The script checks the CSV digest, [reader pin](../../research/citywide/phase-views.json) and each 1924 count. It reads the same vector records as the CSV, so the agreement checks transcription only. The 1924 selection uses a reported start before 1924, with a later end for retired records or no end for current records. The [Arch](CITY_PILOT_BX_BK.md) remains plan-only.

```bash
PYTHONPATH=scripts python - "$PH" <<'PY'
import base64, csv, gzip, hashlib, json, sys
from pathlib import Path
from city_field import pinned_reader
from city_review_index import eligible

root = Path(sys.argv[1])
p = root / "Citywide-review.csv"
assert hashlib.sha256(p.read_bytes()).hexdigest() == "c8a45218c23911ea365f9a78a1c77186afdd607ccaef540dbbe541f7507973b7"
rows = list(csv.DictReader(p.open(encoding="utf-8-sig")))
assert len(rows) == len({r["id"] for r in rows}) == 2002
a = {r["id"].split("/")[0]: r for r in rows if r["aerial"] == "1924"}
maps = json.loads(Path("research/citywide/early-sources.json").read_bytes())["frames"]
assert len(a) == 270 and a.keys() == maps.keys()
assert all(f["missing"] == 0 for f in maps.values())
print("inner joins", [k for k,f in maps.items() if sum(p["inside"] > 0 for p in f["parts"].values()) > 1])
reader = pinned_reader(root / "ChronoNYC-Phases.html", "phase-views.json", "html")
for item in reader["index"]:
    k = item["code"]
    records = json.loads(gzip.decompress(base64.b64decode(item["vectors"])))
    selected = [u for u in records if eligible(u, 1924)]
    o = len(selected)
    v = sum(bool(u[2]) and u[1] != "3347227" for u in selected)
    assert (o, v) == (int(a[k]["outlines"]), int(a[k]["volumes"]))
    n = sum(u[5] == 1920 for u in selected)
    a[k].update(o=o, v=v, n=n)
    if o >= 50 and 10*n >= 9*o:
        print(k, n, o)
for borough in sorted({r["borough"] for r in a.values()}) + ["All"]:
    group = [r for r in a.values() if borough == "All" or r["borough"] == borough]
    full = [r for r in group if r["coverage"] == "full"]
    print(borough, len(group), len(full), sum(r["v"] == 0 for r in full),
          sum(1 <= r["v"] <= 10 for r in full), *(sum(r[k] for r in group) for k in ("o","v","n")))
print("eligible", sum(r["o"] >= 50 for r in a.values()))
print("outline differences", sum(r["o"] != r["v"] for r in a.values()))
print("low counts", [sum(r["coverage"] == "full" and r["v"] <= t for r in a.values()) for t in (5,10,20)])
PY
```
