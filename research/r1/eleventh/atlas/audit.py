"""Closed diagnostic on R1J WebPs. Never fit or write to the candidate."""
from hashlib import sha256
import json
from math import ceil, dist, hypot, sqrt
from pathlib import Path
from statistics import mean, median
import sys

from PIL import Image, ImageDraw
from shapely.geometry import Polygon, Point

ROOT = Path(__file__).resolve().parent
YEARS = ("1924", "1951", "1996", "2024")
AREAS = {"MN": "union_square", "QN": "astoria_33_31"}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def measure(rows):
    valid = [v for v in rows if v is not None]
    n = len(valid)
    if not n:
        return dict(n=0, possible=len(rows))
    errors = sorted(hypot(*v) for v in valid)
    return dict(n=n, possible=len(rows),
                mean_east=round(mean(v[0] for v in valid), 3),
                mean_north=round(mean(v[1] for v in valid), 3),
                rmse=round(sqrt(mean(e**2 for e in errors)), 3),
                median=round(median(errors), 3),
                p95=round(errors[ceil(.95*n)-1], 3), maximum=round(errors[-1], 3))


def proof_sheet(images, subset, output):
    """Optional private RGB re-check. Nulls show the unmarked 2024 location in that year."""
    for start in range(0, len(subset), 6):
        rows = subset[start:start+6]
        sheet = Image.new("RGB", (800, 218*len(rows)))
        for i, row in enumerate(rows):
            for j, year in enumerate(YEARS):
                px = row["pixels"][year]
                x, y = px or row["pixels"]["2024"]
                u, v = int(x), int(y)
                crop = images[year].crop((u-49, v-49, u+49, v+49))
                crop = crop.resize((196, 196), Image.Resampling.NEAREST)
                if px:
                    x, y = 2*(x-u+49), 2*(y-v+49)
                    d = ImageDraw.Draw(crop)
                    d.ellipse((x-12, y-12, x+12, y+12), outline="#ffd471", width=2)
                    d.line((x-3, y, x+3, y), fill="#fe5700", width=2)
                    d.line((x, y-3, x, y+3), fill="#fe5700", width=2)
                sheet.paste(crop, (j*200, i*218))
                label = f'{row["id"]} {year} {px or "withheld"}'
                ImageDraw.Draw(sheet).text((j*200, i*218+196), label)
        sheet.save(output / (rows[0]["id"]+".png"))


def run(review, output=None):
    design = json.loads((ROOT/"design.json").read_text())
    data = json.loads((ROOT/"points.json").read_text())
    original = ROOT.parents[1]/"second/tiles/receipts.json"
    evidence = json.loads(original.read_text())
    assert not design["fit"] and not design["acceptance"] and not design["registration"]
    assert len(data) == sum(len(design[c]) for c in AREAS)
    result = dict(public=False, registration_accepted=False, unit="m",
                  direction="observed year minus 2024, grid east / north",
                  design=digest(ROOT/"design.json"), points=digest(ROOT/"points.json"),
                  receipts=digest(original), areas={})
    for code, slug in AREAS.items():
        folder = review/slug
        scene = json.loads((folder/"scene.json").read_text())
        assert scene["slug"] == slug and scene["crs"] == 32618
        assert scene["source_receipt"] == result["receipts"]
        assert not scene["public"] and not scene["registration_accepted"]
        source = evidence["areas"][slug]
        left, bottom, right, top = scene["box"]
        w, h = scene["images"]["2024"]["size"]
        sx, sy = (right-left)/w, (top-bottom)/h
        assert 0 < sx < 1 and 0 < sy < 1
        rows = [r for r in data if r["slug"] == slug]
        assert len(rows) == len(design[code])
        area = dict(box=scene["box"], scale_xy=[sx, sy], size=[w, h],
                    scene=digest(folder/"scene.json"), webp={}, by_year={})
        result["areas"][slug] = area
        images = {}
        for yr in YEARS:
            meta = scene["images"][yr]
            path = folder/(yr+".webp")
            assert digest(path) == meta["sha256"] and int(yr) == meta["source_year"]
            assert meta["source_tiles"] == source["tiles"]
            images[yr] = Image.open(path).convert("RGB")
            assert images[yr].size == (w, h) and meta["size"] == [w, h]
            assert sha256(images[yr].tobytes()).hexdigest() == meta["rgb_sha256"]
            area["webp"][yr] = meta["sha256"]
        for yr in YEARS[:-1]:
            q = {k: [] for k in ("NW", "NE", "SW", "SE")}
            offsets = {}
            for i, row in enumerate(rows):
                key = row["id"]
                assert key == f"{code}{i+1:02}" and row["label"] == design[code][i][2]
                assert row["reason"] and row["feature"] and row["uncertainty_m"] >= 2.5
                assert set(row["pixels"]) == set(YEARS)
                ref = row["pixels"]["2024"]
                assert ref and 0 <= ref[0] < w and 0 <= ref[1] < h
                quad = ("N" if ref[1] < h/2 else "S")+("W" if ref[0] < w/2 else "E")
                pos = row["pixels"][yr]
                v = None
                if pos:
                    x, y = pos
                    assert 0 <= x < w and 0 <= y < h
                    p = Point(left+sx*x, top-sy*y)
                    masks = scene["masks"].get(yr, {}).get("rings", [])
                    assert all(Polygon(r).distance(p) > row["uncertainty_m"] for r in masks)
                    assert dist(((p.x-left)/sx, (top-p.y)/sy), pos) < 1e-8
                    v = ((x-ref[0])*sx, (ref[1]-y)*sy)
                q[quad].append(v)
                offsets[key] = v
            area["by_year"][yr] = dict(total=measure(offsets.values()),
                quadrants={k: measure(rows_q) for k, rows_q in q.items()},
                en_radius={k: [round(a, 3) for a in (*v, hypot(*v))] if v else None
                           for k, v in offsets.items()})
        if output:
            assert output.is_dir() and not output.resolve().is_relative_to(ROOT.parents[3])
            assert not output.resolve().is_relative_to(review.resolve())
            proof_sheet(images, rows, output)
    return result


if __name__ == "__main__":
    print(json.dumps(run(*map(Path, sys.argv[1:])), indent=2))
