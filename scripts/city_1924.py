"""Test two disputed 1924 study patches against pinned data. Never infer new geometry."""
from pathlib import Path
import argparse
from io import BytesIO
import json

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import Polygon, shape
from shapely import transform

from city_frames import REG, ROOT, BASE, read, digest


def pinned(file, sha):
    data = file.read_bytes()
    if digest(data) != sha:
        raise ValueError(f"Review changed snapshot {file.name}")
    return data


def astoria(cache, window):
    rows = json.loads(pinned(cache / "roofs/astoria_33_31.json", window["sha256"]))
    w, s, e, n = window["bounds"]
    found = {}
    for i, row in enumerate(rows, 1):
        bbl = row["mappluto_bbl"]
        if not "4006230053" <= bbl <= "4006230060":
            continue
        g = shape(row["the_geom"])
        x, y = g.centroid.coords[0]
        found.setdefault(bbl, []).append(dict(row=i, bin=row["bin"], id=row["doitt_id"],
            year=row.get("construction_year"), screen=[round(677*(x-w)/(e-w)), round(677*(n-y)/(n-s))]))
    if len(found) != 8 or any(len(pair) != 2 for pair in found.values()):
        raise ValueError("Check the eight footprint pairs")
    return found


def autocorrelation(strip, start, end):
    # Depth 5 to 84 ft. The provisional start comes from a modern street axis.
    profile = strip[:, start - 170:end - 170].mean(axis=0)
    scores = {k: float(np.corrcoef(profile[:-k], profile[k:])[0, 1]) for k in range(26, 57)}
    if not np.all(np.isfinite(list(scores.values()))):
        raise ValueError("No valid grayscale variation")
    k = max(scores, key=scores.get)
    return dict(start_ft=start, end_exclusive_ft=end, lag_ft=k, r=round(scores[k], 4))


def charlotte(cache, window, manifest):
    axis = read(ROOT / "research/r1/tenth/pilots/results.json")["station"]["axis_xy"]
    x0, x1 = np.array(axis)
    u = (x1-x0) / np.linalg.norm(x1-x0)
    v = np.array([u[1], -u[0]])
    def pt(station, depth):
        return x0 + .3048 * (station*u - depth*v)
    tx = Transformer.from_crs(4326, 6347, always_xy=True)
    features = []
    for layer, field in (("roofs", "sha256"), ("retired", "retired_sha256")):
        data = pinned(cache / layer / "charlotte_st.json", window[field])
        for row in json.loads(data):
            g = transform(shape(row["the_geom"]), tx.transform, interleaved=False)
            features.append((g, dict(layer=layer, bin=row["bin"], year=row.get("construction_year"))))
    cross = {}
    for delta in (-20, 0, 20):
        a, b = 340+delta, 460+delta
        mask = Polygon([pt(a, 0), pt(b, 0), pt(b, 100), pt(a, 100)])
        cross[str(delta)] = [row for g, row in features if g.intersects(mask)]
    tr = Transformer.from_crs(6347, 3857, always_xy=True)
    def pixel(a, d):
        x, y = tr.transform(*pt(a, d))
        grid = 256 * (2 ** window["z"])
        return (np.array([x, -y]) / 40075016.68557849 + .5)*grid - [window["left"], window["top"]]
    points = np.floor([[pixel(a, d) for a in range(170, 480)] for d in range(5, 85)]).astype(int)
    size = window["size"]
    if points.min() < 0 or points.max() >= size:
        raise ValueError("Station outside frame")
    periods = {}
    left, top = window["left"], window["top"]
    for year in ("1924", "1951"):
        image = Image.new("RGBA", (size, size))
        for x in range(left // 256, (left + size - 1) // 256 + 1):
            for y in range(top // 256, (top + size - 1) // 256 + 1):
                url = BASE + manifest["services"][year] + f"/MapServer/tile/18/{y}/{x}"
                path = cache / "aerial" / f"18-{year}-{x}-{y}.tile"
                raw = pinned(path, manifest["aerial"][url]["sha256"])
                image.paste(Image.open(BytesIO(raw)).convert("RGBA"), (256*x-left, 256*y-top))
        def strip(channel):
            return np.asarray(channel)[points[:, :, 1], points[:, :, 0]]
        if strip(image.getchannel("A")).min() != 255:
            raise ValueError("Missing pixels on Charlotte Street")
        grayscale = strip(image.convert("L"))
        periods[year] = [autocorrelation(grayscale, a, b) for a, b in [(170, 300), (300, 480)]]
    return dict(intersections_by_offset_ft=cross, periodicity=periods,
                lot_centers=[np.rint(pixel(a, 50)).astype(int).tolist() for a in (360, 400, 440)])


def run(cache):
    manifest = read(REG / "frame-sources.json")
    windows = {w["code"]: w for w in manifest["windows"]}
    return dict(historical_approval=False, public_export=False,
                astoria=astoria(cache, windows["astoria_33_31"]),
                charlotte=charlotte(cache, windows["charlotte_st"], manifest))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    print(json.dumps(run(parser.parse_args().cache), indent=2, sort_keys=True))
