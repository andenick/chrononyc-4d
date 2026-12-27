"""Independent offline read of the R1H v2 Charlotte Street light frames and P.S. 61 model."""
import argparse
import base64
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image
from shapely import Point, Polygon, union_all

from qa_r1h_weather import ELEMENTS, RAW_SHA

DATES = {"2026-01-15": "neutral", "2026-07-15": "rain", "2026-02-25": "snow"}
V2 = "ae0d90398dfec11b50c155ec8dac2d55820d89b995b79df63ffd03017090a0cb"


def projected_mesh(record):
    """Read this one mesh only. Reject transforms and layout changes instead of assuming identity."""
    raw = base64.b64decode(record["mesh"].split(",", 1)[1], validate=True)
    assert sha256(raw).hexdigest() == record["mesh_sha256"]
    magic, version, size, length, tag = struct.unpack_from("<4sIII4s", raw)
    assert (magic, version, size, tag) == (b"glTF", 2, len(raw), b"JSON")
    h = json.loads(raw[20:20+length])
    assert h["nodes"] == [{"mesh": 0}] and h["scenes"] == [{"nodes": [0]}]
    assert raw[24+length:28+length] == b"BIN\0"
    buf = raw[28+length:]

    def accessor(index, layout, dtype, shape):
        a = h["accessors"][index]
        v = h["bufferViews"][a["bufferView"]]
        assert (a["componentType"], a["type"]) == layout and "sparse" not in a
        assert "byteStride" not in v and v["buffer"] == 0
        return np.frombuffer(buf, dtype=dtype, count=a["count"]*shape,
                             offset=v.get("byteOffset", 0)+a.get("byteOffset", 0))

    faces = []
    for prim in h["meshes"][0]["primitives"]:
        assert prim.get("mode", 4) == 4
        pts = accessor(prim["attributes"]["POSITION"], (5126, "VEC3"), "<f4", 3).reshape(-1, 3)
        triangles = accessor(prim["indices"], (5123, "SCALAR"), "<u2", 1).reshape(-1, 3)
        for face in triangles:
            # Viewer maps Three.js Y-up to local East, North, Up by rotating about X.
            poly = Polygon(pts[face][:, [0, 2]] * [1, -1])
            if poly.area > 0:
                faces.append(poly)
    return union_all(faces)


def inspect(directory: Path, station: Path):
    frames = directory / "frames/charlotte_st"
    receipt = json.loads((frames / "browser.json").read_bytes())
    assert sha256((directory / "v2.html").read_bytes()).hexdigest() == receipt["light"] == V2
    payload = (directory / "light.json").read_bytes()
    assert (json.loads((directory / "observations.json").read_bytes())["payload"]
            == sha256(payload).hexdigest())
    data = json.loads(payload)
    area = data["areas"]["charlotte_st"]
    school, = (r for r in area["records"] if r.get("bin") == "2009865")
    footprint = union_all([Polygon(ring, holes) for ring, *holes in school["parts"]])
    model = projected_mesh(school)
    overlap = model.intersection(footprint).area
    shape = dict(mesh_sha256=school["mesh_sha256"], mesh_m2=model.area, pilot_m2=footprint.area,
                 overlap_m2=overlap, iou=overlap/model.union(footprint).area,
                 discrete_hausdorff_m=model.hausdorff_distance(footprint),
                 tree_centers_inside=sum(footprint.contains(Point(t[1:3])) for t in area["trees"]))
    assert sha256(station.read_bytes()).hexdigest() == RAW_SHA
    matched = {d: {} for d in DATES}
    with gzip.open(station, "rt") as stream:
        for sid, ymd, field, value, measure, quality, source, time in csv.reader(stream):
            iso = ymd[:4] + "-" + ymd[4:6] + "-" + ymd[6:]
            if iso in DATES and field in ELEMENTS:
                assert sid == "USW00094728" and not measure and not quality
                amount = int(value) / (1 if field in ("SNOW", "SNWD") else 10)
                assert data["station"][iso][field] == dict(value=amount, trace=False, quality=quality,
                                                          source=source, time=time)
                assert field not in matched[iso]
                matched[iso][field] = amount
    assert all(len(v) == len(ELEMENTS) for v in matched.values())
    raw = (frames / "frames.json").read_bytes()
    assert sha256(raw).hexdigest() == receipt["frames"]
    rows = json.loads(raw)
    assert len(rows) == 97
    for r in rows:
        assert sha256((frames / r["frame"]).read_bytes()).hexdigest() == r["sha256"]

    def rgb(r):
        with Image.open(frames / r["frame"]) as frame:
            return np.asarray(frame.convert("RGB"), dtype=np.int16)

    comparisons = []
    for iso, cover in DATES.items():
        for hour in (9, 12, 17, 22):
            group = [r for r in rows if r["iso"] == iso and r["hour"] == hour and r["view"] == "high"]
            by_mode = {r["condition"] if r["role"] == "matrix" else r["role"]: r for r in group}
            assert len(group) == len(by_mode) == 6
            assert all(r["trees"] == 726 and r["crowns"] == (iso == "2026-07-15") for r in group)
            dry, weather = by_mode["dry"], by_mode["station"]
            assert dry["sha256"] == by_mode["missing"]["sha256"] == by_mode["repeat"]["sha256"]
            assert weather["cover"] == cover
            assert weather["sha256"] == by_mode["dry" if cover == "neutral" else cover]["sha256"]
            change = (np.abs(rgb(weather) - rgb(dry)).max(axis=2) > 4).sum()
            result = dict(iso=iso, hour=hour, cover=cover, differing_from_dry=int(change))
            if hour == 12:
                red, green, blue = rgb(by_mode["snow"]).transpose(2, 0, 1)
                result["snow_test_green_pixels"] = int(((green > 50) & (green > blue*1.15) & (green > red*1.2)).sum())
            comparisons.append(result)
    return dict(version="R1H v2", light_sha256=V2, source_sha256=RAW_SHA, days=matched,
                frames_sha256=receipt["frames"], verified_pngs=len(rows), shape=shape,
                trees=Counter("off" if not r["trees"] else "crowns" if r["crowns"] else "trunks" for r in rows),
                comparisons=comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("station", type=Path)
    print(json.dumps(inspect(**vars(parser.parse_args())), indent=2))
