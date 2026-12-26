#!/usr/bin/env python3
"""
Sprint 6 & 7: Build Capped KTX2 ETC1S Multi-Era Aerial Ortho Pyramids + Class C
Procedural Vector Streetscape Splatmaps + Zero-Weight OKLab Colorized 1924/1951 Maps.

Enforces mandatory zoom caps from WS18 / ADR-012 / RT-01:
  - 1924 & 1951: z=17..18 (KTX2 ETC1S BW archival + OKLab masked colorized, delta_L* == 0.0)
  - 1996:        z=17..19 (native color KTX2 ETC1S)
  - 2024:        z=17..20 (native color KTX2 ETC1S; showcase-focused z=20 quad)
"""
from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter

from chrononyc.aerial_registration import register_aerial
from chrononyc.dual_slice_pipeline import ARCGIS_ORTHO_SERVICES, PILOT_ZONES, xyz_tile_bounds_wgs84
from chrononyc.nyc_ingestor import lonlat_to_xyz_tile
from chrononyc.oklab_sanborn_colorizer import colorize_archival_oklab_locked

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "processed" / "tier_green_pd_cc"
R2_DIST = REPO_ROOT / "r2_dist"
VIEWER_MAPS = REPO_ROOT / "viewer" / "public" / "maps"
TOKTX = "toktx"
USER_AGENT = "ChronoNYC-4D-Research/0.6 (NYC OTI ArcGIS Online KTX2 pyramid)"

PILOT_R2_SUBDIR = {
    "charlotte_st": "pilot_zone_a_charlotte_st",
    "eastern_pkwy": "pilot_zone_b_eastern_pkwy",
}


def _encode_etc1s_ktx2(png_path: Path, ktx2_path: Path, qlevel: int = 160) -> None:
    res = subprocess.run(
        [
            TOKTX,
            "--t2",
            "--encode", "etc1s",
            "--qlevel", str(qlevel),
            "--clevel", "2",
            "--assign_oetf", "srgb",
            "--genmipmap",
            str(ktx2_path),
            str(png_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"toktx ETC1S failed for {png_path}: {res.stderr}")


def _build_streetscape_splatmap(slug: str, bounds: dict[str, float], size: int = 512) -> np.ndarray:
    """
    Rasterize a 512x512 RGBA procedural streetscape splatmap from live Socrata footprints +
    curated Crotona Park / Mt. Prospect Park / water polygons:
      R = roadbed/trolley corridor (default outside building/park/water)
      G = building lot & bluestone/concrete sidewalk apron
      B = park lawn / urban canopy turf
      A = open water (Mt. Prospect Reservoir historic / Crotona Indian Lake)
    """
    w_min, w_max = bounds["west"], bounds["east"]
    s_min, n_max = bounds["south"], bounds["north"]

    def to_px(lon: float, lat: float) -> tuple[float, float]:
        x = (lon - w_min) / (w_max - w_min) * (size - 1)
        y = (n_max - lat) / (n_max - s_min) * (size - 1)
        return x, y

    road_img = Image.new("L", (size, size), 220)
    bldg_img = Image.new("L", (size, size), 0)
    park_img = Image.new("L", (size, size), 0)
    water_img = Image.new("L", (size, size), 0)

    bd = ImageDraw.Draw(bldg_img)
    pd = ImageDraw.Draw(park_img)
    wd = ImageDraw.Draw(water_img)
    rd = ImageDraw.Draw(road_img)

    # Park & hydrography zones
    if slug == "charlotte_st":
        # Crotona Park (north/west of Crotona Park East)
        park_poly = [to_px(-73.8969, 40.8388), to_px(-73.8884, 40.8388), to_px(-73.8884, 40.8369), to_px(-73.8935, 40.8368), to_px(-73.8969, 40.8355)]
        pd.polygon(park_poly, fill=245)
        rd.polygon(park_poly, fill=20)
        # Crotona Indian Lake
        lake_poly = [to_px(-73.8949, 40.8386), to_px(-73.8937, 40.8385), to_px(-73.8940, 40.8375), to_px(-73.8950, 40.8376)]
        wd.polygon(lake_poly, fill=255)
        pd.polygon(lake_poly, fill=0)
    else:
        # Grand Army Plaza lawn oval + Prospect Park south edge + Mt. Prospect Park east
        oval = [to_px(-73.9708, 40.6749), to_px(-73.9693, 40.6733)]
        pd.ellipse(oval, fill=210)
        pp_south = [to_px(-73.9738, 40.6723), to_px(-73.9653, 40.6723), to_px(-73.9653, 40.6701), to_px(-73.9738, 40.6701)]
        pd.polygon(pp_south, fill=235)
        rd.polygon(pp_south, fill=25)
        # Historic Mount Prospect Reservoir basin mask (east of Central Library)
        res_poly = [to_px(-73.9672, 40.6732), to_px(-73.9656, 40.6732), to_px(-73.9656, 40.6718), to_px(-73.9672, 40.6718)]
        wd.polygon(res_poly, fill=220)

    # Live building footprints -> G channel (slightly expanded to approximate sidewalk apron)
    gj_path = DATA_DIR / f"{slug}_buildings.geojson"
    if gj_path.exists():
        fc = json.loads(gj_path.read_text(encoding="utf-8"))
        for feat in fc.get("features", []):
            geom = feat.get("geometry") or {}
            gtype = geom.get("type")
            polys = geom.get("coordinates", []) if gtype == "MultiPolygon" else [geom.get("coordinates", [])]
            for poly in polys:
                if not poly or not poly[0]:
                    continue
                pts = [to_px(c[0], c[1]) for c in poly[0]]
                if len(pts) >= 3:
                    bd.polygon(pts, fill=255)
                    rd.polygon(pts, fill=30)

    # Soft feather for realistic mask edges (zero hard aliasing during OKLab chroma transfer)
    bldg_img = bldg_img.filter(ImageFilter.GaussianBlur(radius=1.5))
    park_img = park_img.filter(ImageFilter.GaussianBlur(radius=2.0))
    water_img = water_img.filter(ImageFilter.GaussianBlur(radius=1.2))
    road_img = road_img.filter(ImageFilter.GaussianBlur(radius=1.0))

    return np.stack([
        np.array(road_img, dtype=np.uint8),
        np.array(bldg_img, dtype=np.uint8),
        np.array(park_img, dtype=np.uint8),
        np.array(water_img, dtype=np.uint8),
    ], axis=-1)


def _fetch_arcgis_tile(session: requests.Session, service: str, z: int, x: int, y: int) -> Image.Image | None:
    url = f"https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/{service}/MapServer/tile/{z}/{y}/{x}"
    resp = session.get(url, timeout=20)
    if resp.status_code != 200 or len(resp.content) < 512:
        return None
    try:
        return Image.open(io.BytesIO(resp.content)).convert("RGB")
    except Exception:
        return None


def _stitch_zoom_grid(session: requests.Session, service: str, z: int, x_min: int, x_max: int, y_min: int, y_max: int, target_max_px: int = 1024) -> tuple[Image.Image, int]:
    gw = x_max - x_min + 1
    gh = y_max - y_min + 1
    canvas = Image.new("RGB", (gw * 256, gh * 256), (15, 23, 42))
    fetched = 0
    for dy, ty in enumerate(range(y_min, y_max + 1)):
        for dx, tx in enumerate(range(x_min, x_max + 1)):
            tile = _fetch_arcgis_tile(session, service, z, tx, ty)
            if tile is not None:
                if tile.size != (256, 256):
                    tile = tile.resize((256, 256), Image.Resampling.BILINEAR)
                canvas.paste(tile, (dx * 256, dy * 256))
                fetched += 1
    if canvas.width > target_max_px or canvas.height > target_max_px:
        canvas = canvas.resize((target_max_px, target_max_px), Image.Resampling.LANCZOS)
    return canvas, fetched


def build_pilot_maps(slug: str) -> dict:
    cfg = PILOT_ZONES[slug]
    cx17, cy17 = lonlat_to_xyz_tile(cfg.center_lon, cfg.center_lat, 17)
    x_min, x_max = cx17 - 1, cx17 + 1
    y_min, y_max = cy17 - 1, cy17 + 1
    bounds = xyz_tile_bounds_wgs84(x_min, y_min, x_max, y_max, 17)

    out_r2 = R2_DIST / PILOT_R2_SUBDIR[slug] / "maps"
    out_viewer = VIEWER_MAPS / slug
    tmp_dir = Path("/tmp/chrononyc_map_build") / slug
    out_r2.mkdir(parents=True, exist_ok=True)
    out_viewer.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Procedural streetscape splatmap (512x512 RGBA PNG so alpha stays crisp & lossless)
    splat = _build_streetscape_splatmap(slug, bounds, size=512)
    splat_path = out_r2 / "streetscape_splat.png"
    Image.fromarray(splat, mode="RGBA").save(splat_path, format="PNG", optimize=True)
    (out_viewer / splat_path.name).write_bytes(splat_path.read_bytes())

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    # 2. Capped pyramids: 1924/1951 (z=18 capped, 1024px KTX2 ETC1S), 1996 (z=19 capped), 2024 (z=20 showcase quad + z=18 base)
    layers_meta = []
    max_delta_L_all = 0.0
    for year, target_z, px_cap in [(1924, 18, 1024), (1951, 18, 1024), (1996, 19, 1024), (2024, 18, 1024)]:
        service = ARCGIS_ORTHO_SERVICES[year]
        scale = 2 ** (target_z - 17)
        zx0, zx1 = x_min * scale, (x_max + 1) * scale - 1
        zy0, zy1 = y_min * scale, (y_max + 1) * scale - 1

        # Reuse already-verified z=17 stitched PNG when target is 1924/1951/1996/2024 fallback, fetch higher zoom directly for crisp detail
        img_hi, fetched = _stitch_zoom_grid(session, service, target_z, zx0, zx1, zy0, zy1, target_max_px=px_cap)
        if fetched == 0:
            fallback_png = DATA_DIR / "orthos" / f"{slug}_{year}.png"
            img_hi = Image.open(fallback_png).convert("RGB").resize((px_cap, px_cap), Image.Resampling.LANCZOS)

        if year in (1924, 1951):
            if fetched != (zx1-zx0+1)*(zy1-zy0+1):
                raise RuntimeError(f"Incomplete z18 mosaic for {slug} {year}")
            img_hi, registration = register_aerial(img_hi, slug, year, bounds)
            # Archival BW KTX2
            bw_png = tmp_dir / f"{slug}_{year}_bw.png"
            bw_ktx = out_r2 / f"ortho_{year}_bw.ktx2"
            gray = img_hi.convert("L").convert("RGB")
            gray.save(bw_png, format="PNG")
            _encode_etc1s_ktx2(bw_png, bw_ktx, qlevel=140)
            (out_viewer / bw_ktx.name).write_bytes(bw_ktx.read_bytes())

            # Zero-weight OKLab luminance-locked colorized KTX2
            splat_hi = np.array(Image.fromarray(splat, mode="RGBA").resize((px_cap, px_cap), Image.Resampling.BILINEAR))
            col_arr, delta_L = colorize_archival_oklab_locked(np.array(gray, dtype=np.uint8), splat_hi)
            max_delta_L_all = max(max_delta_L_all, delta_L)
            col_png = tmp_dir / f"{slug}_{year}_color.png"
            col_ktx = out_r2 / f"ortho_{year}_color.ktx2"
            Image.fromarray(col_arr, mode="RGB").save(col_png, format="PNG")
            _encode_etc1s_ktx2(col_png, col_ktx, qlevel=160)
            (out_viewer / col_ktx.name).write_bytes(col_ktx.read_bytes())

            layers_meta.append({
                "year": year,
                "max_zoom": target_z,
                "color_mode": "material_guided_colorized",
                "color_epistemic_tier": 3,
                "max_delta_L": delta_L,
                "registration": registration,
                "bw_url": f"./maps/{slug}/{bw_ktx.name}",
                "color_url": f"./maps/{slug}/{col_ktx.name}",
                "bytes_bw": bw_ktx.stat().st_size,
                "bytes_color": col_ktx.stat().st_size,
                "tiles_fetched": fetched,
            })
        else:
            col_png = tmp_dir / f"{slug}_{year}_native.png"
            col_ktx = out_r2 / f"ortho_{year}_native.ktx2"
            img_hi.save(col_png, format="PNG")
            _encode_etc1s_ktx2(col_png, col_ktx, qlevel=170)
            (out_viewer / col_ktx.name).write_bytes(col_ktx.read_bytes())
            layers_meta.append({
                "year": year,
                "max_zoom": target_z,
                "color_mode": "native_color",
                "color_epistemic_tier": 1,
                "max_delta_L": 0.0,
                "bw_url": f"./maps/{slug}/{col_ktx.name}",
                "color_url": f"./maps/{slug}/{col_ktx.name}",
                "bytes_bw": col_ktx.stat().st_size,
                "bytes_color": col_ktx.stat().st_size,
                "tiles_fetched": fetched,
            })

    # 2024 z=20 focused center-showcase detail patch (4x4 z=20 tiles = 1024x1024 KTX2 ETC1S)
    cx20, cy20 = lonlat_to_xyz_tile(cfg.center_lon, cfg.center_lat, 20)
    z20_img, z20_fetched = _stitch_zoom_grid(session, ARCGIS_ORTHO_SERVICES[2024], 20, cx20 - 2, cx20 + 1, cy20 - 2, cy20 + 1, target_max_px=1024)
    z20_bounds = xyz_tile_bounds_wgs84(cx20 - 2, cy20 - 2, cx20 + 1, cy20 + 1, 20)
    z20_png = tmp_dir / f"{slug}_2024_z20.png"
    z20_ktx = out_r2 / "ortho_2024_z20_patch.ktx2"
    z20_img.save(z20_png, format="PNG")
    _encode_etc1s_ktx2(z20_png, z20_ktx, qlevel=175)
    (out_viewer / z20_ktx.name).write_bytes(z20_ktx.read_bytes())

    manifest = {
        "pilot_slug": slug,
        "bounds_wgs84": bounds,
        "splatmap_url": f"./maps/{slug}/streetscape_splat.png",
        "splatmap_bytes": splat_path.stat().st_size,
        "z20_patch": {
            "year": 2024,
            "zoom": 20,
            "url": f"./maps/{slug}/{z20_ktx.name}",
            "bytes": z20_ktx.stat().st_size,
            "bounds_wgs84": z20_bounds,
            "tiles_fetched": z20_fetched,
        },
        "colorization_method": "oklab_masked_reinhard_sanborn_v1",
        "max_delta_L": max_delta_L_all,
        "zoom_cap_policy": {"1924": 18, "1951": 18, "1996": 19, "2024": 20},
        "layers": layers_meta,
    }
    text = json.dumps(manifest, indent=2) + "\n"
    (out_r2 / "maps_manifest.json").write_text(text, encoding="utf-8")
    (out_viewer / "maps_manifest.json").write_text(text, encoding="utf-8")
    return manifest


def main() -> int:
    for slug in PILOT_ZONES:
        m = build_pilot_maps(slug)
        total_mb = (
            m["splatmap_bytes"]
            + m["z20_patch"]["bytes"]
            + sum(
                l["bytes_color"] + (l["bytes_bw"] if l["bw_url"] != l["color_url"] else 0)
                for l in m["layers"]
            )
        ) / (1024 * 1024)
        print(
            f"Maps {slug}: {total_mb:.2f} MB KTX2/splat, max_delta_L={m['max_delta_L']:.2e}, "
            f"layers={[(l['year'], l['max_zoom'], l['tiles_fetched']) for l in m['layers']]}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
