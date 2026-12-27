"""Attach provisional aerial readings to private R1J scenes. No warp or calibration."""
import argparse
import json
from math import ceil, hypot, isfinite, sqrt
from pathlib import Path
from statistics import mean, median

from shapely.geometry import Point, Polygon
from r1h_light import ROOT, require, digest

HERE = ROOT / "research/r1/eleventh"
PLAN = json.loads((HERE / "ground/design.json").read_bytes())
YEARS = [str(y) for y in PLAN["years"]]
ALL = YEARS + ["2024"]


def summary(rows):
    valid = [r["delta"] for r in rows if r["delta"] is not None]
    lengths = sorted(hypot(*q) for q in valid)
    counts = {key: sum(r["state"] == key for r in rows) for key in ("observed", "masked", "missing")}
    out = dict(attempted=len(rows), **counts)
    if lengths:
        out.update(rmse=sqrt(mean(x*x for x in lengths)), median=median(lengths),
                   p95=lengths[ceil(.95*len(lengths))-1], maximum=lengths[-1],
                   mean_east=mean(x for x, _ in valid), mean_north=mean(y for _, y in valid))
    return {k: round(v, 4) for k, v in out.items()}


def analyze(scene, points):
    slug = scene["slug"]
    frame = PLAN["areas"][slug]
    require(scene["public"] is False and frame["box"] == scene["box"], "Wrong extent")
    x0, y0, x1, y1 = frame["box"]
    w, h = frame["images"]["2024"]["size"]
    for y in ALL:
        im = frame["images"][y]
        require(im["size"] == [w, h] and im["sha256"] == scene["images"][y]["sha256"], "Wrong frame")
    masks = {y: [Polygon(ring) for ring in v["rings"]] for y, v in scene.get("masks", {}).items()}

    def world(pair):
        u, v = pair
        require(isfinite(u) and isfinite(v) and 0 <= u < w and 0 <= v < h, "Off sheet")
        return x0 + u*(x1-x0)/w, y1 - v*(y1-y0)/h

    marks = []
    for p in points:
        require(p["slug"] == slug and p["id"] and p["id"] not in {m["id"] for m in marks}, "Identity")
        require(all(isinstance(p[k], str) and p[k].strip() for k in ["label", "feature", "reason"]), "Description")
        scale = p["uncertainty_m"]
        require(isfinite(scale) and scale > 0 and set(p["pixels"]) == set(ALL), "Missing reading or uncertainty")
        ref = p["pixels"]["2024"]
        east, north = world(ref)
        quadrant = ("N" if ref[1] < h/2 else "S") + ("W" if ref[0] < w/2 else "E")
        mark = {k: p[k] for k in ["id", "label", "feature", "reason", "uncertainty_m"]}
        mark.update(ref=ref, quadrant=quadrant, observations={})
        for y in YEARS:
            pixel = p["pixels"][y]
            state, delta = "missing", None
            if pixel is not None:
                ex, ny = world(pixel)
                if any(mask.distance(Point(ex, ny)) <= scale for mask in masks.get(y, [])):
                    state = "masked"
                else:
                    state = "observed"
                    delta = [round(ex-east, 6), round(ny-north, 6)]
            mark["observations"][y] = dict(state=state, delta=delta)
        marks.append(mark)
    require(bool(marks), "No marks")
    stats = {y: {q: summary([m["observations"][y] for m in marks if q == "all" or q == m["quadrant"]])
                 for q in ["all", "NW", "NE", "SW", "SE"]} for y in YEARS}
    return dict(accepted=False, fitted=False, width=w, height=h, marks=marks, stats=stats)


def generate(source, destination, log):
    for d in [destination, log]:
        require(not d.resolve().is_relative_to(ROOT), "Use private folders")
    require(source.resolve() != destination.resolve(), "Use a fresh copy")
    points = []
    for name in ["pilots", "atlas"]:
        points.extend(json.loads((HERE / name / "points.json").read_bytes()))
    require({p["slug"] for p in points} == set(PLAN["areas"]), "Inventory")
    report, pending = {}, []
    for slug, spec in PLAN["areas"].items():
        rel = Path("review") / slug / "scene.json"
        raw = (source / rel).read_bytes()
        require(digest(raw) == spec["scene"], "R1J compact scene drift")
        scene = json.loads(raw)
        target = destination / rel
        require(not target.is_symlink() and target.resolve().is_relative_to(destination.resolve()), "Linked target")
        require(json.loads(target.read_bytes()) == scene, "Data changed")
        for y in ALL:
            item = scene["images"][y]
            require(item["path"] == f"review/{slug}/{y}.webp", "Unexpected reference")
            require(digest((destination / item["path"]).read_bytes()) == item["sha256"], "Source drift")
        record = analyze(scene, [p for p in points if p["slug"] == slug])
        scene["ground"] = report[slug] = record
        pending.append((target, json.dumps(scene, separators=(",", ":"), ensure_ascii=False, allow_nan=False)))
        print(slug, len(record["marks"]), {y: record["stats"][y]["all"]["observed"] for y in YEARS})
    for f, text in pending:
        f.write_text(text)
    log.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["source", "destination", "log"]:
        cli.add_argument(key, type=Path)
    generate(**vars(cli.parse_args()))
