"""Offline consistency checks. No network or imagery required."""
import csv
import json
from pathlib import Path

folder = Path(__file__).resolve().parent
with (folder.parents[1] / "followup" / "queue.csv").open() as stream:
    scope = {r["id"] for r in csv.DictReader(stream)
             if r["area"] == "union_square" and r["priority"] in {"P1", "P2"}}
decisions = json.loads((folder / "decisions.json").read_text())
receipts = json.loads((folder / "receipts.json").read_text())
index = {r["id"]: r for r in receipts}
assert len(receipts) == len(index)
assert scope == {r["id"] for r in decisions} and len(scope) == len(decisions) == 13
for r in receipts:
    assert r["note"] and r["url"].startswith("https://")
    assert not r["export_allowed_public_tiles"]
    assert (r["sha256"] is None) == (r["http"] != 200)
    if r["sha256"]:
        assert len(r["sha256"]) == 64 and int(r["sha256"], 16)
for d in decisions:
    assert all(d[f] for f in ("finding", "limitation", "next", "evidence"))
    assert set(d["evidence"]) <= index.keys()
    assert any(index[e]["sha256"] for e in d["evidence"])
print(f"Checked {len(decisions)} Manhattan decisions and {len(receipts)} receipts")

# Optional local replay against the original private scratch directories.
if __name__ == "__main__":
    import sys
    if len(sys.argv) == 1:
        sys.exit(0)
    import hashlib
    import itertools
    import re
    from collections import Counter
    from pyproj import Transformer
    from shapely.geometry import Point, shape
    from shapely import transform as map_coords

    def transform(fn, geom):
        return map_coords(geom, fn, interleaved=False)

    scratch = Path(sys.argv[1])
    recent = scratch / "r1c-mn"
    prior = scratch / "r1-archives"
    for r in receipts:
        if r["sha256"] and r["origin"] == "new":
            payload = recent / r["id"].removeprefix("MN3-")
            assert hashlib.sha256(payload.read_bytes()).hexdigest() == r["sha256"]

    def rows(name):
        return json.loads((recent / name).read_text())

    project = Transformer.from_crs(4326, 32618, always_xy=True).transform
    park = transform(project, shape(rows("PROP")[0]["multipolygon"]))
    assert park.is_valid and round(park.area, 1) == 26320.9

    def band(point):
        if park.covers(point):
            return "inside"
        return "ring" if point.distance(park) <= 15 else "other"

    census = json.loads((prior / "MTREE").read_text())
    c = Counter((band(Point(project(float(r["longitude"]), float(r["latitude"])))), r["status"])
                for r in census)
    assert c == {("inside", "Alive"): 26, ("inside", "Dead"): 3, ("ring", "Alive"): 17,
                 ("other", "Alive"): 193, ("other", "Dead"): 7, ("other", "Stump"): 3}
    forestry = [(band(transform(project, shape(r["location"]))), r) for r in rows("TREE")]
    inside = [r for b, r in forestry if b == "inside"]
    assert Counter(b for b, r in forestry) == {"inside": 224, "ring": 17, "other": 257}
    assert Counter(r["tpstructure"] for r in inside) == {
        "Full": 159, "Retired": 45, "Stump": 19, "Stump - Uprooted": 1}
    assert sum(bool(r.get("planteddate")) for r in inside) == 6
    assert sum(r["tpstructure"] == "Full" and r["tpcondition"] == "Dead" for r in inside) == 1

    stations = {r["station_id"]: r for r in rows("STA")}
    entrances = [r for r in rows("APERTURE") if r["stop_name"] == "14 St-Union Sq"]
    bad = Counter(r["station_id"] for r in entrances if any(
        r[k] != stations[r["station_id"]][k] for k in ("stop_name", "gtfs_stop_id", "complex_id")))
    assert len(entrances) == 12 and bad == {"12": 4, "117": 2}
    xy = [transform(project, shape(r["entrance_georeference"])) for r in entrances]
    assert round(min(a.distance(b) for a, b in itertools.combinations(xy, 2)), 3) == 14.852
    for path, n in [(recent / "Y1903TXT", 0), (recent / "Y1904TXT", 30), (prior / "BRONXDIR", 61)]:
        with path.open() as stream:
            assert sum(bool(re.search(r"\b31 +union +sq +W\b", line, re.I)) for line in stream) == n
    bank = next(r for r in json.loads((prior / "FP").read_text())
                if r["bin"] == "1017788" and r["doitt_id"] == "170387")
    area = transform(project, shape(bank["the_geom"])).area
    assert abs(area - 878.35) < 0.02
    assert abs(100 * (area / (52 * 125 * 0.3048**2) - 1) - 45.45) < 0.01
    print("New payload hashes, two tree populations, bank area, station conflicts and directory counts verified")
