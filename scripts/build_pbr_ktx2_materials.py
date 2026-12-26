#!/usr/bin/env python3
"""
Sprint 7: Synthesize 12 Tileable 1024x1024 KTX2 PBR Material Sets from WS12_material_swatches.json
(ETC1S sRGB Albedo + UASTC Linear Normal + UASTC Packed ORM [R=AO, G=Roughness, B=Metalness])
plus 1024x1024 4x4 Interior Mapping Room Atlas (ETC1S sRGB).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
SWATCHES_PATH = REPO_ROOT / "research" / "wave6_hyperplan" / "catalogs" / "WS12_material_swatches.json"
OUT_VIEWER = REPO_ROOT / "viewer" / "public" / "materials_ktx2_1k"
OUT_R2 = REPO_ROOT / "r2_dist" / "shared" / "materials_ktx2_1k"
OUT_2K_DEFAULT = REPO_ROOT / "data" / "raw" / "materials_ktx2_2k"
OUT_VIEWER_2K = REPO_ROOT / "viewer" / "public" / "materials_ktx2_2k"
TOKTX = shutil.which("toktx") or str(Path.home() / ".local" / "ktx" / "bin" / "toktx")
SIZE = 1024  # true 1024x1024 default PBR KTX2 sets per WS18 RT-11; --tier 2k builds optional desktop pack


def _hex_to_rgb(h: str) -> np.ndarray:
    hx = h.lstrip("#")
    return np.array([int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)], dtype=np.float32) / 255.0


def _tileable_fbm(res: int, seed: int, freq_base: int = 8) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((res, res), dtype=np.float32)
    amp = 0.5
    for oct_i in range(4):
        freq = freq_base * (2 ** oct_i)
        grid = rng.random((freq, freq), dtype=np.float32)
        # Upsample smoothly with wrapping by tiling 3x3 then cropping center
        tiled = np.tile(grid, (3, 3))
        up = np.array(
            Image.fromarray((tiled * 255).astype(np.uint8), mode="L").resize((res * 3, res * 3), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        acc += amp * up[res:res * 2, res:res * 2]
        amp *= 0.5
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


def _height_to_normal(height: np.ndarray, strength: float = 2.6) -> np.ndarray:
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    dz = np.ones_like(height)
    inv_len = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz + 1e-8)
    nx = (-dx * inv_len) * 0.5 + 0.5
    ny = (dy * inv_len) * 0.5 + 0.5
    nz = (dz * inv_len) * 0.5 + 0.5
    return np.rint(np.clip(np.stack([nx, ny, nz], axis=-1), 0.0, 1.0) * 255.0).astype(np.uint8)


def _synthesize_pattern(mat_id: str, seed: int, res: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (variation_0_1, height_0_1, ao_0_1) matching material architectural bonding."""
    fbm = _tileable_fbm(res, seed, freq_base=8)
    yy, xx = np.mgrid[0:res, 0:res]

    if "brick" in mat_id:
        rows = 16
        cols = 8
        row_h = res / rows
        col_w = res / cols
        row_idx = np.floor(yy / row_h).astype(np.int32)
        x_shift = (xx + (row_idx % 2) * (col_w * 0.5)) % res
        ry = (yy % row_h) / row_h
        rx = (x_shift % col_w) / col_w
        mortar = (ry < 0.11) | (rx < 0.06)
        brick_hash = ((row_idx * 37 + np.floor(x_shift / col_w).astype(np.int32) * 17 + seed) % 13) / 13.0
        height = np.where(mortar, 0.25 + 0.08 * fbm, 0.72 + 0.16 * fbm + 0.10 * brick_hash)
        ao = np.where(mortar, 0.62, 0.94 + 0.06 * fbm)
        var = np.where(mortar, -0.35, (brick_hash - 0.5) * 0.28 + (fbm - 0.5) * 0.18)
    elif "belgian" in mat_id or "bluestone" in mat_id:
        rows = 8 if "belgian" in mat_id else 4
        cols = 4 if "belgian" in mat_id else 4
        row_h = res / rows
        col_w = res / cols
        row_idx = np.floor(yy / row_h).astype(np.int32)
        x_shift = (xx + (row_idx % 2) * (col_w * 0.5)) % res
        ry = (yy % row_h) / row_h
        rx = (x_shift % col_w) / col_w
        joint = (ry < 0.06) | (rx < 0.04)
        stone_hash = ((row_idx * 19 + np.floor(x_shift / col_w).astype(np.int32) * 41 + seed) % 11) / 11.0
        height = np.where(joint, 0.22, 0.76 + 0.14 * fbm + 0.08 * stone_hash)
        ao = np.where(joint, 0.58, 0.95)
        var = np.where(joint, -0.25, (stone_hash - 0.5) * 0.18 + (fbm - 0.5) * 0.16)
    elif "brownstone" in mat_id or "limestone" in mat_id or "terracotta" in mat_id:
        rows = 8
        row_h = res / rows
        ry = (yy % row_h) / row_h
        rx = (xx % (res / 4)) / (res / 4)
        seam = (ry < 0.04) | (rx < 0.025)
        height = np.where(seam, 0.35, 0.78 + 0.14 * fbm)
        ao = np.where(seam, 0.70, 0.96)
        var = np.where(seam, -0.18, (fbm - 0.5) * 0.14)
    elif "clapboard" in mat_id:
        rows = 16
        ry = (yy % (res / rows)) / (res / rows)
        height = 0.25 + 0.75 * ry
        ao = 0.65 + 0.35 * np.clip(ry * 2.5, 0.0, 1.0)
        var = (fbm - 0.5) * 0.08 - (1.0 - ry) * 0.08
    elif "enamel_panel" in mat_id:
        # Richard Meier white enameled aluminum rain-screen panels (crisp grid seams)
        rows = 4
        cols = 4
        ry = (yy % (res / rows)) / (res / rows)
        rx = (xx % (res / cols)) / (res / cols)
        seam = (ry < 0.025) | (rx < 0.025)
        height = np.where(seam, 0.28, 0.88 + 0.04 * fbm)
        ao = np.where(seam, 0.68, 0.98)
        var = np.where(seam, -0.22, (fbm - 0.5) * 0.04)
    elif "curtain_wall" in mat_id:
        # Reflective architectural curtain wall glazing with slim aluminum transoms
        rows = 4
        cols = 4
        ry = (yy % (res / rows)) / (res / rows)
        rx = (xx % (res / cols)) / (res / cols)
        mullion = (ry < 0.035) | (rx < 0.03)
        height = np.where(mullion, 0.85, 0.45 + 0.05 * fbm)
        ao = np.where(mullion, 0.88, 0.96)
        var = np.where(mullion, -0.35, (fbm - 0.5) * 0.14)
    elif "shingle" in mat_id:
        rows = 16
        cols = 12
        row_h = res / rows
        col_w = res / cols
        row_idx = np.floor(yy / row_h).astype(np.int32)
        x_shift = (xx + (row_idx % 2) * (col_w * 0.5)) % res
        ry = (yy % row_h) / row_h
        rx = (x_shift % col_w) / col_w
        gap = (ry < 0.09) | (rx < 0.05)
        tab_hash = ((row_idx * 29 + np.floor(x_shift / col_w).astype(np.int32) * 13) % 9) / 9.0
        height = np.where(gap, 0.28, 0.68 + 0.18 * ry + 0.10 * fbm)
        ao = np.where(gap, 0.60, 0.90 + 0.08 * ry)
        var = np.where(gap, -0.28, (tab_hash - 0.5) * 0.22 + (fbm - 0.5) * 0.16)
    elif "cast_iron" in mat_id:
        rib = 0.5 + 0.5 * np.sin((xx / res) * 2.0 * np.pi * 8.0)
        height = 0.50 + 0.25 * rib + 0.15 * fbm
        ao = 0.78 + 0.22 * rib
        var = (fbm - 0.5) * 0.18 + (rib - 0.5) * 0.12
    elif "cornice" in mat_id:
        rib = 0.5 + 0.5 * np.sin((xx / res) * 2.0 * np.pi * 16.0)
        height = 0.4 + 0.45 * rib + 0.15 * fbm
        ao = 0.75 + 0.25 * rib
        var = (fbm - 0.5) * 0.14 + (rib - 0.5) * 0.10
    else:
        # bronze / party-wall plaster scar
        height = fbm
        ao = 0.72 + 0.28 * fbm
        var = (fbm - 0.5) * 0.32
        if "party_wall" in mat_id:
            # Diagonal dark waterproof tar band + vertical ghost chimney flue stripe
            flue = (np.abs(xx - res * 0.35) < res * 0.06)
            tar = (yy > res * 0.62) & (yy < res * 0.88)
            var = np.where(flue, var - 0.26, var)
            var = np.where(tar, var - 0.35, var)
            ao = np.where(flue | tar, 0.55, ao)

    return var.astype(np.float32), height.astype(np.float32), ao.astype(np.float32)


EXTRA_ARCHITECTURAL_MATERIALS = [
    {
        "material_id": "mat_meier_white_enamel_panel",
        "base_color_hex": "#ECEFF1",
        "roughness": 0.26,
        "metallic": 0.35,
        "wet_roughness": 0.12,
        "default_color_epistemic_tier": 1,
    },
    {
        "material_id": "mat_curtain_wall_architectural_glass",
        "base_color_hex": "#4C6B80",
        "roughness": 0.12,
        "metallic": 0.72,
        "wet_roughness": 0.06,
        "default_color_epistemic_tier": 1,
    },
    {
        "material_id": "mat_asphalt_shingle_roof",
        "base_color_hex": "#3B3E44",
        "roughness": 0.90,
        "metallic": 0.0,
        "wet_roughness": 0.35,
        "default_color_epistemic_tier": 1,
    },
    {
        "material_id": "mat_cast_iron_storefront_dark",
        "base_color_hex": "#23282D",
        "roughness": 0.42,
        "metallic": 0.55,
        "wet_roughness": 0.18,
        "default_color_epistemic_tier": 1,
    },
]


def _encode_ktx2(png_path: Path, ktx2_path: Path, mode: str) -> None:
    if mode == "etc1s_srgb":
        args = [TOKTX, "--t2", "--encode", "etc1s", "--qlevel", "145", "--assign_oetf", "srgb", "--genmipmap"]
    elif mode == "uastc_normal":
        args = [TOKTX, "--t2", "--encode", "uastc", "--uastc_quality", "1", "--zcmp", "12", "--assign_oetf", "linear", "--genmipmap"]
    else:  # uastc_orm
        args = [TOKTX, "--t2", "--encode", "uastc", "--uastc_quality", "1", "--zcmp", "12", "--assign_oetf", "linear", "--genmipmap"]
    args.extend([str(ktx2_path), str(png_path)])
    res = subprocess.run(args, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"toktx failed ({mode}) on {png_path}: {res.stderr}")


def _build_interior_atlas(out_png: Path, res: int = 1024) -> None:
    """Build 4x4 room interior atlas (parlor, utility, library loft, retail, dark/gutted cells)."""
    img = Image.new("RGB", (res, res), (16, 18, 22))
    draw = ImageDraw.Draw(img)
    cell = res // 4
    palettes = [
        ((232, 204, 152), (168, 128, 92), (96, 72, 54)),   # warm tenement parlor
        ((198, 186, 162), (132, 122, 108), (78, 74, 70)),  # dim hallway
        ((240, 220, 178), (156, 132, 104), (92, 68, 48)),  # brownstone library
        ((216, 228, 240), (144, 156, 170), (88, 96, 106)), # civic double height
    ]
    for r in range(4):
        for c in range(4):
            x0, y0 = c * cell, r * cell
            x1, y1 = x0 + cell - 1, y0 + cell - 1
            if r == 3:
                # Bottom row: gutted/black ruin cavities (for ruined/boarded windows)
                draw.rectangle([x0, y0, x1, y1], fill=(12, 11, 10))
                draw.rectangle([x0 + 18, y0 + 24, x1 - 18, y1 - 18], fill=(24, 18, 14))
                continue
            ceil_c, wall_c, floor_c = palettes[(r + c) % len(palettes)]
            # Back wall
            draw.rectangle([x0, y0, x1, y1], fill=wall_c)
            # Ceiling trapezoid
            draw.polygon([(x0, y0), (x1, y0), (x1 - 36, y0 + 42), (x0 + 36, y0 + 42)], fill=ceil_c)
            # Floor trapezoid
            draw.polygon([(x0, y1), (x1, y1), (x1 - 36, y1 - 44), (x0 + 36, y1 - 44)], fill=floor_c)
            # Back wall inner glow frame / bookshelf / framed picture hint
            draw.rectangle([x0 + 42, y0 + 52, x1 - 42, y1 - 54], fill=(
                min(255, int(wall_c[0] * 1.15)),
                min(255, int(wall_c[1] * 1.10)),
                min(255, int(wall_c[2] * 1.02)),
            ))
            # Soft warm lamp spot
            lx = x0 + cell // 2 + ((c - 1) * 18)
            ly = y0 + 68
            draw.ellipse([lx - 26, ly - 26, lx + 26, ly + 26], fill=(255, 236, 188))
    img.save(out_png, format="PNG")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build ChronoNYC 4D KTX2 PBR material library")
    ap.add_argument("--tier", choices=("1k", "2k"), default="1k", help="1k (default, 1024px) or optional 2k (2048px desktop pack)")
    ap.add_argument("--out-dir", type=Path, help="Override output directory (2k defaults to .gitignore'd data/raw/materials_ktx2_2k)")
    ap.add_argument("--materials", help="Optional comma-separated subset of material_ids")
    ap.add_argument("--sync-viewer-2k", action="store_true", help="Opt-in local copy to viewer/public/materials_ktx2_2k (never writes to r2_dist)")
    args = ap.parse_args(argv)

    res_px = 2048 if args.tier == "2k" else SIZE
    folder_name = f"materials_ktx2_{args.tier}"
    if args.tier == "2k":
        primary_out = args.out_dir or OUT_2K_DEFAULT
        mirror_out = OUT_VIEWER_2K if args.sync_viewer_2k else None
    else:
        primary_out = args.out_dir or OUT_R2
        mirror_out = None if args.out_dir else OUT_VIEWER

    swatches = json.loads(SWATCHES_PATH.read_text(encoding="utf-8"))
    all_materials = list(swatches["materials"]) + EXTRA_ARCHITECTURAL_MATERIALS
    if args.materials:
        wanted = {m.strip() for m in args.materials.split(",") if m.strip()}
        all_materials = [m for m in all_materials if m["material_id"] in wanted]
        if not all_materials:
            raise ValueError(f"No matching materials found for --materials={args.materials!r}")

    primary_out.mkdir(parents=True, exist_ok=True)
    if mirror_out is not None:
        mirror_out.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(f"/tmp/chrononyc_pbr_build_{args.tier}")
    tmp_dir.mkdir(parents=True, exist_ok=True)

    manifest_entries = []
    total_bytes = 0
    for idx, mat in enumerate(all_materials):
        mid = mat["material_id"]
        base = _hex_to_rgb(mat["base_color_hex"])
        var, height, ao = _synthesize_pattern(mid, seed=100 + idx * 13, res=res_px)

        albedo = np.clip(base[None, None, :] * (1.0 + var[..., None]), 0.02, 0.98)
        albedo_u8 = np.rint(albedo * 255.0).astype(np.uint8)
        normal_u8 = _height_to_normal(height, strength=3.0)

        rough = np.clip(float(mat["roughness"]) + (0.5 - height) * 0.14, 0.05, 0.99)
        metal = np.full_like(rough, float(mat["metallic"]))
        orm_u8 = np.rint(np.stack([np.clip(ao, 0.0, 1.0), rough, metal], axis=-1) * 255.0).astype(np.uint8)

        a_png = tmp_dir / f"{mid}_albedo.png"
        n_png = tmp_dir / f"{mid}_normal.png"
        o_png = tmp_dir / f"{mid}_orm.png"
        Image.fromarray(albedo_u8, mode="RGB").save(a_png)
        Image.fromarray(normal_u8, mode="RGB").save(n_png)
        Image.fromarray(orm_u8, mode="RGB").save(o_png)

        a_ktx = primary_out / f"{mid}_albedo.ktx2"
        n_ktx = primary_out / f"{mid}_normal.ktx2"
        o_ktx = primary_out / f"{mid}_orm.ktx2"
        _encode_ktx2(a_png, a_ktx, "etc1s_srgb")
        _encode_ktx2(n_png, n_ktx, "uastc_normal")
        _encode_ktx2(o_png, o_ktx, "uastc_orm")

        for k in (a_ktx, n_ktx, o_ktx):
            if mirror_out is not None:
                (mirror_out / k.name).write_bytes(k.read_bytes())
            total_bytes += k.stat().st_size

        manifest_entries.append({
            "material_id": mid,
            "base_color_hex": mat["base_color_hex"],
            "roughness": mat["roughness"],
            "metallic": mat["metallic"],
            "wet_roughness": mat["wet_roughness"],
            "default_color_epistemic_tier": mat["default_color_epistemic_tier"],
            "albedo_url": f"./{folder_name}/{a_ktx.name}",
            "normal_url": f"./{folder_name}/{n_ktx.name}",
            "orm_url": f"./{folder_name}/{o_ktx.name}",
            "desktop_2k_upgrade_slot": f"materials_ktx2_2k/{mid}_*.ktx2",
        })

    # Shared 4x4 Interior Mapping room atlas (1024px for 1k, 2048px optional for 2k)
    int_png = tmp_dir / "interior_rooms_4x4.png"
    int_ktx = primary_out / "interior_rooms_4x4.ktx2"
    _build_interior_atlas(int_png, res=res_px)
    _encode_ktx2(int_png, int_ktx, "etc1s_srgb")
    if mirror_out is not None:
        (mirror_out / int_ktx.name).write_bytes(int_ktx.read_bytes())
    total_bytes += int_ktx.stat().st_size

    manifest = {
        "catalog_id": swatches["catalog_id"],
        "policy_version": "2.0.0",
        "tier": args.tier,
        "packing": "R=AO, G=Roughness, B=Metalness (UASTC linear)",
        "default_resolution": res_px,
        "interior_atlas_url": f"./{folder_name}/{int_ktx.name}",
        "total_bytes": total_bytes,
        "materials": manifest_entries,
    }
    text = json.dumps(manifest, indent=2) + "\n"
    (primary_out / "materials_manifest.json").write_text(text, encoding="utf-8")
    if mirror_out is not None:
        (mirror_out / "materials_manifest.json").write_text(text, encoding="utf-8")
    print(f"Built {len(manifest_entries)} PBR KTX2 sets ({args.tier}, {res_px}px) + 4x4 interior atlas: {total_bytes / (1024 * 1024):.2f} MB -> {primary_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
