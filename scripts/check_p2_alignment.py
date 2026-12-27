"""Independent image and street checks. Does not modify any pilot geometry.

Use the original, unwarped 6 by 6 z18 OTI mosaic resampled to 1024 pixels.
The script uses NYC's public Street Centerline API, never private map tiles.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
from pathlib import Path

import numpy as np
import requests
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
CENTERLINES = "https://data.cityofnewyork.us/resource/inkn-q76z.geojson"
NYC_GRID = Transformer.from_crs(4326, 32618, always_xy=True)
RAW_SHA256 = "d44f0c69c992861818a39a58fb8708e7a1277ba105ce9b61c97e8cf522b21d2f"


def manifest(slug):
    return json.loads((ROOT / "viewer/public/maps" / slug / "maps_manifest.json").read_text())


def grid_xy(bounds, u, v):
    return np.array(NYC_GRID.transform(
        bounds["west"] + u * (bounds["east"] - bounds["west"]) / 1024,
        bounds["north"] - v * (bounds["north"] - bounds["south"]) / 1024,
    ))


def shadow_samples(gray, threshold):
    # Independent of the 16 registration controls. Sample the two distinct
    # pier shadows below the crossbar and above the occluded feet.
    samples = []
    for y in range(557, 563):
        xs = np.flatnonzero(gray[y, 455:501] < threshold) + 455
        runs = [r for r in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1) if len(r) >= 5]
        if len(runs) == 2:
            samples.append([np.mean([r.mean() for r in runs]) + .5, y + .5])
    if len(samples) != 6:
        raise ValueError("Both pier silhouettes must be distinct on all six scan lines")
    return np.array(samples)


def fetch_mosaic():
    from build_map_pyramids import ARCGIS_ORTHO_SERVICES, PILOT_ZONES, _stitch_zoom_grid, lonlat_to_xyz_tile

    zone = PILOT_ZONES["eastern_pkwy"]
    x, y = lonlat_to_xyz_tile(zone.center_lon, zone.center_lat, 17)
    with requests.Session() as session:
        image, fetched = _stitch_zoom_grid(
            session, ARCGIS_ORTHO_SERVICES[1924], 18, 2*x-2, 2*x+3, 2*y-2, 2*y+3
        )
    if fetched != 36:
        raise ValueError(f"Only {fetched}/36 OTI tiles available")
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def check_shadow(path):
    data = path.read_bytes() if path else fetch_mosaic()
    digest = hashlib.sha256(data).hexdigest()
    if digest != RAW_SHA256:
        raise ValueError("Re-identify the shadow ROI before using a different mosaic")
    with Image.open(io.BytesIO(data)) as source:
        gray = np.asarray(source.convert("L"))
    survey = json.loads((ROOT / "data/processed/tier_green_pd_cc/surveyed_heroes.json").read_text())
    geom = shape(survey["3347227"]["geometry"])
    ref = np.array(NYC_GRID.transform(*geom.envelope.centroid.coords[0]))
    doc = manifest("eastern_pkwy")
    layer = next(l for l in doc["layers"] if l["year"] == 1924)
    affine = np.array(layer["registration"]["inverse_affine_px"])
    rows = []
    for threshold in (90, 110, 130, 150):
        uv = shadow_samples(gray, threshold)
        corrected = np.linalg.solve(affine[:, :2], (uv - affine[:, 2]).T)
        offsets = grid_xy(doc["bounds_wgs84"], *corrected).T - ref
        rows.append({"threshold": threshold, "median_raw_pixel": np.median(uv, axis=0).tolist(),
                     "median_east_north_m": np.median(offsets, axis=0).round(2).tolist()})
    return {"image_sha256": digest, "epoch": 1924, "survey_bin": "3347227", "samples": rows,
            "interpretation": "shadow versus footprint displacement only", "placement_error_m": None}


def check_corridor(slug, label, points):
    params = {"$where": f"full_street_name='{label}' AND rw_type='1'", "$limit": 2000}
    response = requests.get(CENTERLINES, params=params, timeout=30)
    response.raise_for_status()
    features = response.json()["features"]
    if not 0 < len(features) < params["$limit"]:
        raise ValueError(f"Incomplete street coverage for {label}")
    bounds = manifest(slug)["bounds_wgs84"]
    route = LineString([grid_xy(bounds, *p) for p in points])
    lines = {}
    for feature in features:
        geom = shape(feature["geometry"])
        parts = geom.geoms if geom.geom_type == "MultiLineString" else [geom]
        for line in parts:
            xy = LineString([NYC_GRID.transform(*pt[:2]) for pt in line.coords])
            if xy.distance(route) < 30:
                lines.setdefault(feature["properties"]["physicalid"], []).append(xy)
    if not lines:
        raise ValueError(f"No nearby roads for {label}")
    center = unary_union([g for group in lines.values() for g in group])
    distances = [route.interpolate(t, normalized=True).distance(center) for t in np.linspace(0, 1, 101)]
    return {"street": label, "physical_ids": sorted(lines), "route_length_m": round(route.length, 1),
            "sample_count": len(distances), "median_m": round(float(np.median(distances)), 2),
            "p90_m": round(float(np.percentile(distances, 90)), 2), "max_m": round(max(distances), 2),
            "historical_tracks_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mosaic", type=Path, nargs="?", help="Cached PNG. Omit to fetch 36 OTI tiles.")
    args = parser.parse_args()
    code = (ROOT / "viewer/src/scene/MapLayerEngine.ts").read_text()
    route_source = code.split("const route =", 1)[1].split(";", 1)[0]
    routes = [json.loads(s) for s in re.findall(r"\[\[.*?\]\]", route_source, re.S)]
    pilots = [("charlotte_st", "BOSTON RD"), ("eastern_pkwy", "EASTERN PKWY")]
    report = {"shadow": check_shadow(args.mosaic), "crs": "EPSG:32618", "street_source": CENTERLINES,
              "corridors": [check_corridor(*pilot, r) for pilot, r in zip(pilots, routes, strict=True)]}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
