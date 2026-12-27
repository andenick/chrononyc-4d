"""Private, bounded OTI acquisition and reprojection for the two expansion areas.

The date-specific images honor their native Web Mercator georeferencing. They
are not accepted ground registrations. Derivatives remain outside this checkout.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import requests
from PIL import Image
from pyproj import Transformer
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research/expansion"
META = ROOT / "research/r1/aerial"
AREA_IDS = ("union_square", "astoria_33_31")
YEARS = (1924, 1951, 1996, 2024)
SIZE = 1024
RES = 2 * np.pi * 6378137 / (256 * 2**18)
HOST = "https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/"
ATTRIBUTION = "NYC Office of Technology and Innovation, CC BY 4.0. Cropped and reprojected by ChronoNYC 4D."


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def grid(area: dict) -> dict:
    """Target pixel centers in zero-based global zoom-18 pixel-center coordinates."""
    ox, oy = Transformer.from_crs(4326, 32618, always_xy=True).transform(*area["center"], errcheck=True)
    w, s, e, n = area["box"]
    if not (w < 0 < e and s < 0 < n and 0 < e-w < 800 and 0 < n-s < 800):
        raise ValueError("Invalid study area")
    dx, dy = (e-w)/SIZE, (n-s)/SIZE
    t = np.arange(SIZE) + 0.5
    u, v = np.meshgrid(ox+w+t*dx, oy+n-t*dy)
    x, y = Transformer.from_crs(32618, 3857, always_xy=True).transform(u, v, errcheck=True)
    x = x/RES + 2**25 - 0.5
    y = 2**25 - y/RES - 0.5
    # Include the full interpolation footprint. Never synthesize missing borders.
    def tile_range(a):
        return range(int(np.floor(a.min())//256), int(np.ceil(a.max())//256)+1)
    tiles = [(i, j) for j in tile_range(y) for i in tile_range(x)]
    if not 1 < len(tiles) <= 64:
        raise ValueError("Unexpected tile count")
    return dict(x=x, y=y, dx=dx, dy=dy, origin=[ox,oy], tiles=tiles)


def decode(content):
    with Image.open(io.BytesIO(content)) as im:
        if im.size != (256,256) or im.convert("RGBA").getchannel("A").getextrema() != (255,255):
            raise ValueError("Wrong tile dimensions or missing coverage")
        rgb = np.asarray(im.convert("RGB"))
        gray = np.asarray(im.convert("L"))
        if np.ptp(gray) == 0:
            raise ValueError("Blank tile")
        return rgb


def stitch(layout, raw):
    tiles = layout["tiles"]
    if len(tiles) != len(raw) or set(tiles) != set(raw):
        raise ValueError("Missing or duplicate tiles")
    i0, j0 = tiles[0]
    i1, j1 = tiles[-1]
    if len(tiles) != (1+i1-i0)*(1+j1-j0):
        raise ValueError("Incomplete rectangle")
    rgb = np.empty(((1+j1-j0)*256,(1+i1-i0)*256,3),np.uint8)
    for i,j in tiles:
        u,v = (i-i0)*256, (j-j0)*256
        rgb[v:v+256,u:u+256] = decode(raw[i,j])
    # Subtract the integer origin in float64 before reducing to float32.
    x = (layout["x"] - i0*256).astype(np.float32)
    y = (layout["y"] - j0*256).astype(np.float32)
    if x.min() < 0 or y.min() < 0 or x.max() > rgb.shape[1]-1 or y.max() > rgb.shape[0]-1:
        raise ValueError("Warp would sample outside image")
    warped = cv2.remap(rgb, x, y, interpolation=cv2.INTER_LINEAR)
    return rgb, warped


def retrieve(directory, url):
    cache = directory / (url.split("/tile/")[1].replace("/", "-") + ".tile")
    if cache.exists():
        return cache.read_bytes()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=(429,500,502,503,504))
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        response = session.get(url, timeout=25, headers={"User-Agent":"ChronoNYC4D-OTI-review/1.0"})
        response.raise_for_status()
        content = response.content
        decode(content)
        cache.write_bytes(content)
        return content


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")


def run_area(output, slug, probes, record):
    area = json.loads((SOURCE / f"{slug}.json").read_text())
    layout = grid(area)
    ox, oy = layout["origin"]
    w, s, e, n = area["box"]
    dx, dy = layout["dx"], layout["dy"]
    bounds = [ox+w, oy+s, ox+e, oy+n]
    for year in YEARS:
        probe = next(p for p in probes if p["year"] == year and p["slug"] == slug)
        base, rest = probe["url"].split("/tile/18/")
        if not base.startswith(HOST) or not base.endswith("/MapServer"):
            raise ValueError("Unknown OTI service")
        target = output / slug
        cache = target / "raw" / str(year)
        cache.mkdir(parents=True, exist_ok=True)
        tiles = layout["tiles"]
        urls = {xy:f"{base}/tile/18/{xy[1]}/{xy[0]}" for xy in tiles}
        pin = tuple(map(int, rest.split("/")[::-1]))
        if pin not in tiles or digest(retrieve(cache,urls[pin])) != probe["sha256"]:
            raise ValueError(f"Center tile changed since source review: {slug} {year}")
        with ThreadPoolExecutor(5) as pool:
            raw = dict(zip(tiles, pool.map(lambda xy: retrieve(cache,urls[xy]), tiles)))
        entries = [{"url":urls[xy], "sha256":digest(raw[xy]), "bytes":len(raw[xy])} for xy in tiles]
        if len({row["sha256"] for row in entries}) != len(entries):
            raise ValueError("Identical tile payloads at distinct locations")
        receipt = META / slug / f"{year}.json"
        prior = json.loads(receipt.read_text()) if receipt.exists() else None
        if prior and prior["tiles"] != entries:
            raise ValueError("OTI sources changed. Review before updating the pinned inputs.")
        rgb, warped = stitch(layout, raw)
        Image.fromarray(rgb).save(cache / "unwarped.png")
        png = target / f"{year}.png"
        jpg = target / f"{year}.jpg"
        Image.fromarray(warped).save(png)
        Image.fromarray(warped).save(jpg, quality=93, subsampling=0)
        world = f"{dx:.12f}\n0\n0\n{-dy:.12f}\n{ox+w+dx/2:.9f}\n{oy+n-dy/2:.9f}\n"
        for ext in ("jgw", "pgw"):
            (target/f"{year}.{ext}").write_text(world)
        info = {
            "slug":slug, "year":year, "attribution":ATTRIBUTION, "credit_url":"https://creativecommons.org/licenses/by/4.0/",
            "public":False, "registration_accepted":False, "registration":"native XYZ georeference only",
            "size":[SIZE,SIZE], "epsg":32618, "origin_utm":layout["origin"], "box":area["box"],
            "bounds_utm_edges":bounds, "pixel_size_m":[dx,dy], "source_epsg":3857, "source_zoom":18,
            "first_tile_xy":tiles[0], "last_tile_xy":tiles[-1], "expected_tiles":len(tiles), "invalid_pixels":0,
            "coverage_note":"Invalid pixel count refers to missing alpha or sampling footprint only. Consult review metadata for opaque defects.",
            "jpg_sha256":digest(jpg.read_bytes()), "png_sha256":digest(png.read_bytes()),
            "assembled_at":prior["assembled_at"] if prior else datetime.now(timezone.utc).isoformat(),
            "tiles":entries,
        }
        write_json(target/f"{year}.json", info)
        if record:
            write_json(receipt, info)
        print(slug, year, len(tiles), "tiles", jpg.stat().st_size, "bytes", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--record", action="store_true", help="Write attribution and receipts only in research/r1/aerial")
    args = p.parse_args()
    dest = args.output.resolve()
    if dest.is_relative_to(ROOT) or any("drive" in x.lower() or "argon" in x.lower() for x in dest.parts):
        p.error("Use local storage outside checkout and sync folders")
    probes = json.loads((SOURCE/"aerial.json").read_text())
    for slug in AREA_IDS:
        run_area(dest, slug, probes, args.record)


if __name__=="__main__":
    main()
