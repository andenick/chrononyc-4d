"""
4 Clean-Room LoD3 Hero Landmark Builders (Sprint 8 / ADR-015):
  1. Brooklyn Public Library Central Library (bldg_bk_central_library_1941, BBL 3011830002)
  2. Soldiers' & Sailors' Memorial Arch (bldg_bk_gap_arch_1892)
  3. Mount Prospect Reservoir & Standpipe Tower (bldg_bk_mt_prospect_reservoir_1856, 1856-1940)
  4. P.S. 061 Francisco Oller (Bronx Block 2939 Lot 45, BIN 2009865, 1921, 5 stories)
"""
from __future__ import annotations

import math
from pathlib import Path

from chrononyc.architectural_grammars import GlbMeshBuilder


def build_central_library_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """Githens & Keally (1941) curved Indiana limestone Open-Book wings + gilded-bronze portal screen."""
    mb = GlbMeshBuilder()
    # Stepped granite podium terrace
    mb.add_box(-36.0, 36.0, -24.0, 20.0, 0.0, 1.8, 1, 1, 0.05)

    # Concave sweeping central facade facing Grand Army Plaza (-Z/+X curved arc approximated cleanly with 9 segments)
    n_seg = 9
    r_inner = 28.0
    r_outer = 42.0
    for i in range(n_seg):
        a0 = math.radians(-145.0 + i * (110.0 / n_seg))
        a1 = math.radians(-145.0 + (i + 1) * (110.0 / n_seg))
        ix0, iz0 = r_inner * math.cos(a0), 22.0 + r_inner * math.sin(a0)
        ix1, iz1 = r_inner * math.cos(a1), 22.0 + r_inner * math.sin(a1)
        ox0, oz0 = r_outer * math.cos(a0), 22.0 + r_outer * math.sin(a0)
        ox1, oz1 = r_outer * math.cos(a1), 22.0 + r_outer * math.sin(a1)
        # Concave limestone facade facing plaza
        mb.add_quad((ix0, 1.8, iz0), (ix1, 1.8, iz1), (ix1, 18.2, iz1), (ix0, 18.2, iz0), 0, 0, 2.2, 4.0, 1, 1, 0.0, 0.06)
        mb.add_quad((ox1, 1.8, oz1), (ox0, 1.8, oz0), (ox0, 18.2, oz0), (ox1, 18.2, oz1), 0, 0, 3.0, 4.0, 1, 1, 0.0, 0.08)
        mb.add_quad((ix0, 18.2, iz0), (ix1, 18.2, iz1), (ox1, 18.2, oz1), (ox0, 18.2, oz0), 0, 0, 2.2, 2.2, 1, 1, 0.0, 0.05)

    # Flatbush Ave & Eastern Pkwy wing masses
    mb.add_box(-33.0, -14.0, -21.0, 10.0, 1.8, 17.5, 1, 1, 0.06)
    mb.add_box(14.0, 33.0, -21.0, 10.0, 1.8, 17.5, 1, 1, 0.06)

    # Monumental entrance pavilion + gilded-bronze screen framing
    mb.add_box(-9.0, 9.0, -10.0, 2.0, 1.8, 22.2, 1, 1, 0.04)
    # Recessed bronze screen panel highlight (tall vertical screen fins)
    for x_off in (-5.5, -2.75, 0.0, 2.75, 5.5):
        mb.add_box(x_off - 0.55, x_off + 0.55, -10.9, -9.9, 1.8, 19.6, 1, 1, 0.02)

    return mb.write_glb(
        out_path,
        "mat_indiana_oolitic_limestone_buff",
        {"hero_landmark": "central_library_1941", "accent_material": "mat_gilded_carved_portal_bronze", "triangles": mb.triangle_count},
        offset_xz=offset_xz,
    )


def build_soldiers_sailors_arch_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """John H. Duncan (1892) granite triumphal arch with open vaulted barrel passage & bronze quadriga plinth."""
    mb = GlbMeshBuilder()
    # Two massive granite piers leaving open central archway (-5.2..+5.2 m)
    mb.add_box(-12.2, -5.2, -6.5, 6.5, 0.0, 16.5, 1, 1, 0.12)
    mb.add_box(5.2, 12.2, -6.5, 6.5, 0.0, 16.5, 1, 1, 0.12)
    # Stepped base plinths
    mb.add_box(-13.0, -4.8, -7.2, 7.2, 0.0, 2.4, 1, 1, 0.14)
    mb.add_box(4.8, 13.0, -7.2, 7.2, 0.0, 2.4, 1, 1, 0.14)
    # Vaulted arch ring segments spanning piers
    n_arch = 8
    for i in range(n_arch):
        a0 = math.pi * (i / n_arch)
        a1 = math.pi * ((i + 1) / n_arch)
        x0, y0 = 5.2 * math.cos(a0), 11.2 + 5.2 * math.sin(a0)
        x1, y1 = 5.2 * math.cos(a1), 11.2 + 5.2 * math.sin(a1)
        mb.add_quad((x0, y0, -6.5), (x1, y1, -6.5), (x1, y1, 6.5), (x0, y0, 6.5), 0, 0, 1.5, 3.0, 1, 1, 0.0, 0.12)
    # Entablature & stepped attic story
    mb.add_box(-12.6, 12.6, -6.8, 6.8, 16.5, 22.8, 1, 1, 0.10)
    mb.add_box(-13.2, 13.2, -7.3, 7.3, 16.5, 17.6, 1, 1, 0.10)
    # Verdigris bronze Quadriga pedestal & silhouette sculpture mass
    mb.add_box(-4.2, 4.2, -3.5, 3.5, 22.8, 25.0, 1, 1, 0.08)
    mb.add_box(-2.8, 2.8, -2.0, 2.0, 25.0, 27.6, 1, 1, 0.05)  # Quadriga chariot & Victory
    # Side Army/Navy sculpture plinths
    mb.add_box(-12.2, -9.2, -7.8, -5.8, 2.4, 9.8, 1, 1, 0.08)
    mb.add_box(9.2, 12.2, -7.8, -5.8, 2.4, 9.8, 1, 1, 0.08)

    return mb.write_glb(
        out_path,
        "mat_indiana_oolitic_limestone_buff",
        {"hero_landmark": "soldiers_sailors_arch_1892", "accent_material": "mat_oxidized_statuary_bronze_verdigris", "triangles": mb.triangle_count},
        offset_xz=offset_xz,
    )


def build_mt_prospect_reservoir_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """Mount Prospect Reservoir (1856-1940) sloped embankment, masonry gatehouse & brick/stone water tower."""
    mb = GlbMeshBuilder()
    # Outer trapezoidal embankment berm (4 sides) around open water basin
    mb.add_box(-44.0, 44.0, 26.0, 36.0, 0.0, 6.4, 2, 2, 0.10)
    mb.add_box(-44.0, 44.0, -36.0, -26.0, 0.0, 6.4, 2, 2, 0.10)
    mb.add_box(-44.0, -34.0, -26.0, 26.0, 0.0, 6.4, 2, 2, 0.10)
    mb.add_box(34.0, 44.0, -26.0, 26.0, 0.0, 6.4, 2, 2, 0.10)
    # Stone gatehouse on north wall
    mb.add_box(-5.5, 5.5, 25.0, 32.0, 6.4, 13.8, 2, 2, 0.08)
    # Cylindrical / octagonal Mount Prospect Standpipe Tower (NW corner)
    n_sides = 12
    r_base, r_top = 4.6, 3.9
    tx, tz = -39.0, 29.5
    for i in range(n_sides):
        a0 = 2.0 * math.pi * i / n_sides
        a1 = 2.0 * math.pi * (i + 1) / n_sides
        mb.add_quad(
            (tx + r_base * math.cos(a0), 6.4, tz + r_base * math.sin(a0)),
            (tx + r_base * math.cos(a1), 6.4, tz + r_base * math.sin(a1)),
            (tx + r_top * math.cos(a1), 32.0, tz + r_top * math.sin(a1)),
            (tx + r_top * math.cos(a0), 32.0, tz + r_top * math.sin(a0)),
            0, 0, 1.0, 6.0, 2, 2, 0.0, 0.12,
        )
        # Conical cap
        mb.add_tri(
            (tx + (r_top + 0.3) * math.cos(a0), 32.0, tz + (r_top + 0.3) * math.sin(a0)),
            (tx + (r_top + 0.3) * math.cos(a1), 32.0, tz + (r_top + 0.3) * math.sin(a1)),
            (tx, 37.5, tz),
            (0, 0), (1, 0), (0.5, 1), 2, 2, 0.0, 0.08,
        )

    return mb.write_glb(
        out_path,
        "mat_belgian_block_granite_paver",
        {"hero_landmark": "mt_prospect_reservoir_1856_1940", "triangles": mb.triangle_count},
        offset_xz=offset_xz,
    )


def build_ps61_bronx_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """P.S. 061 Francisco Oller (Bronx Block 2939 Lot 45, BIN 2009865, 1550 Crotona Park East, 1921, 5 fl)."""
    mb = GlbMeshBuilder()
    # Collegiate Gothic H-plan masonry wings (~46m x 26m, 5 stories ~21m)
    mb.add_box(-23.0, 23.0, -7.0, 7.0, 0.0, 21.0, 1, 1, 0.15)
    mb.add_box(-23.0, -11.0, -15.0, 15.0, 0.0, 21.8, 1, 1, 0.15)
    mb.add_box(11.0, 23.0, -15.0, 15.0, 0.0, 21.8, 1, 1, 0.15)
    # Central limestone entrance bay + towered parapet gables
    mb.add_box(-6.0, 6.0, 6.5, 9.5, 0.0, 24.5, 1, 1, 0.12)
    mb.add_box(-23.4, -10.6, 13.8, 15.4, 21.8, 23.8, 1, 1, 0.14)
    mb.add_box(10.6, 23.4, 13.8, 15.4, 21.8, 23.8, 1, 1, 0.14)
    # Roof stair penthouse
    mb.add_box(-3.5, 3.5, -3.5, 3.5, 21.0, 24.2, 1, 1, 0.12)

    return mb.write_glb(
        out_path,
        "mat_hudson_river_common_red_brick",
        {"hero_landmark": "ps61_francisco_oller_bronx_1921", "bbl": "2029390045", "bin": "2009865", "triangles": mb.triangle_count},
        offset_xz=offset_xz,
    )
