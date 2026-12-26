"""
6 Clean-Room Multi-Material LoD3 Hero & Plaza Monument Builders (Policy v2.0):
  1. Soldiers' & Sailors' Memorial Arch (BIN 3347227, LP-00821, 1892) — ZERO WINDOWS!
  2. Bailey Fountain (Grand Army Plaza north oval, 1932) — ZERO WINDOWS!
  3. McKim, Mead & White Columns & Park Pavilions (1894-1901) — ZERO WINDOWS!
  4. Brooklyn Public Library Central Library (BIN 3029665, LP-01963, 1941) — blank curve + gilded portal + wing slots!
  5. Mount Prospect Reservoir & Standpipe Tower (1856-1940) — ZERO WINDOWS!
  6. P.S. 061 Francisco Oller (Bronx BIN 2009865, 1921, 5 fl) — Collegiate Gothic multi-material!
"""
from __future__ import annotations

import math
from pathlib import Path

from chrononyc.architectural_grammars import GlbMeshBuilder

MAT_LIMESTONE = "mat_indiana_oolitic_limestone_buff"
MAT_GRANITE = "mat_belgian_block_granite_paver"
MAT_VERDIGRIS = "mat_oxidized_statuary_bronze_verdigris"
MAT_GILDED = "mat_gilded_carved_portal_bronze"
MAT_BRICK = "mat_hudson_river_common_red_brick"
MAT_DARK = "mat_cast_iron_storefront_dark"
MAT_ROOF = "mat_ny_bluestone_sidewalk_flag"


def build_soldiers_sailors_arch_lod3(
    out_path: Path,
    offset_xz: tuple[float, float] = (0.0, 0.0),
    yaw_rad: float = 0.125,
) -> Path:
    """
    John H. Duncan (1892) granite/limestone triumphal arch (LP-00821 / BIN 3347227).
    Sculptural multi-material geometry: coffered open barrel vault, archivolt, 4 engaged
    fluted Doric columns, Army/Navy bronze reliefs, & verdigris Quadriga with 4 horses.
    HARD POLICY: win_style=0 on EVERY SINGLE FACE.
    """
    mb = GlbMeshBuilder(default_material=MAT_LIMESTONE)

    # 1. Stepped granite podium plinths leaving clear central carriage arch (-5.1..+5.1 m)
    mb.add_box(-12.6, -4.6, -6.5, 6.5, 0.0, 2.8, 1, 1, 0.12, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(4.6, 12.6, -6.5, 6.5, 0.0, 2.8, 1, 1, 0.12, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(-13.2, -4.3, -7.1, 7.1, 0.0, 1.0, 1, 1, 0.14, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(4.3, 13.2, -7.1, 7.1, 0.0, 1.0, 1, 1, 0.14, win_style=0, material_id=MAT_GRANITE)

    # 2. Twin massive limestone/granite piers
    mb.add_box(-12.0, -5.1, -6.0, 6.0, 2.8, 15.8, 1, 1, 0.08, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(5.1, 12.0, -6.0, 6.0, 2.8, 15.8, 1, 1, 0.08, win_style=0, material_id=MAT_LIMESTONE)
    # Recessed decorative blind arch framing spandrels (no windows)
    mb.add_box(-12.25, -4.85, -6.25, 6.25, 11.4, 12.2, 1, 1, 0.10, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(4.85, 12.25, -6.25, 6.25, 11.4, 12.2, 1, 1, 0.10, win_style=0, material_id=MAT_GRANITE)

    # 3. True 12-segment open semicircular barrel-vaulted passage + projecting archivolt rings
    n_arch = 12
    r_in, r_out = 5.1, 6.25
    spring_y = 10.6
    for i in range(n_arch):
        a0 = math.pi * (i / n_arch)
        a1 = math.pi * ((i + 1) / n_arch)
        x0, y0 = r_in * math.cos(a0), spring_y + r_in * math.sin(a0)
        x1, y1 = r_in * math.cos(a1), spring_y + r_in * math.sin(a1)
        ox0, oy0 = r_out * math.cos(a0), spring_y + r_out * math.sin(a0)
        ox1, oy1 = r_out * math.cos(a1), spring_y + r_out * math.sin(a1)
        # Inner coffered vault soffit
        mb.add_quad((x0, y0, -6.0), (x1, y1, -6.0), (x1, y1, 6.0), (x0, y0, 6.0), 0, 0, 1.0, 2.5, 1, 1, 0.0, 0.16, 0, material_id=MAT_GRANITE)
        # North & South spandrel fill up to y=16.8
        mb.add_quad((x0, y0, 6.0), (x1, y1, 6.0), (x1, 17.2, 6.0), (x0, 17.2, 6.0), 0, 0, 0.8, 1.5, 1, 1, 0.0, 0.08, 0, material_id=MAT_LIMESTONE)
        mb.add_quad((x1, y1, -6.0), (x0, y0, -6.0), (x0, 17.2, -6.0), (x1, 17.2, -6.0), 0, 0, 0.8, 1.5, 1, 1, 0.0, 0.08, 0, material_id=MAT_LIMESTONE)
        # Projecting archivolt voussoir trim on both faces
        mb.add_quad((x0, y0, 6.32), (x1, y1, 6.32), (ox1, oy1, 6.32), (ox0, oy0, 6.32), 0, 0, 0.6, 0.4, 1, 1, 0.0, 0.06, 0, material_id=MAT_LIMESTONE)
        mb.add_quad((x1, y1, -6.32), (x0, y0, -6.32), (ox0, oy0, -6.32), (ox1, oy1, -6.32), 0, 0, 0.6, 0.4, 1, 1, 0.0, 0.06, 0, material_id=MAT_LIMESTONE)

    # 4. 4 Engaged Fluted Doric Columns flanking the arch on North & South faces
    for col_x in (-6.8, 6.8):
        for col_z in (-6.2, 6.2):
            mb.add_box(col_x - 1.1, col_x + 1.1, col_z - 1.0, col_z + 1.0, 2.8, 4.0, 1, 1, 0.10, win_style=0, material_id=MAT_GRANITE)
            mb.add_cylinder(col_x, col_z, 4.0, 15.0, 0.86, 0.74, n_sides=10, t_tier=1, c_tier=1, soot=0.07, cap_top=True, material_id=MAT_LIMESTONE)
            mb.add_box(col_x - 1.05, col_x + 1.05, col_z - 0.95, col_z + 0.95, 15.0, 16.0, 1, 1, 0.09, win_style=0, material_id=MAT_LIMESTONE)

    # 5. Classical Entablature, Projecting Dentil Cornice & Stepped Attic Story
    mb.add_box(-12.4, 12.4, -6.2, 6.2, 16.0, 17.6, 1, 1, 0.09, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-13.4, 13.4, -7.2, 7.2, 17.6, 18.8, 1, 1, 0.10, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-12.0, 12.0, -5.8, 5.8, 18.8, 22.8, 1, 1, 0.07, win_style=0, material_id=MAT_LIMESTONE)
    # Recessed bronze inscription frieze plaque on north & south attic faces
    mb.add_box(-7.5, 7.5, 5.72, 6.0, 19.6, 21.8, 1, 1, 0.05, win_style=0, material_id=MAT_GILDED)
    mb.add_box(-7.5, 7.5, -6.0, -5.72, 19.6, 21.8, 1, 1, 0.05, win_style=0, material_id=MAT_GILDED)
    mb.add_box(-12.7, 12.7, -6.5, 6.5, 22.8, 23.6, 1, 1, 0.09, win_style=0, material_id=MAT_GRANITE)

    # 6. Flanking Army & Navy Verdigris-Bronze Sculptural Reliefs on South Pedestals
    for sx in (-9.6, 9.6):
        mb.add_box(sx - 2.0, sx + 2.0, 6.0, 8.6, 0.0, 3.6, 1, 1, 0.12, win_style=0, material_id=MAT_GRANITE)
        mb.add_box(sx - 1.5, sx + 1.5, 6.3, 8.2, 3.6, 8.8, 1, 1, 0.08, win_style=0, material_id=MAT_VERDIGRIS)
        mb.add_box(sx - 0.9, sx + 0.9, 6.5, 7.8, 8.8, 11.4, 1, 1, 0.06, win_style=0, material_id=MAT_VERDIGRIS)

    # 7. Monumental Verdigris-Bronze Quadriga Group (MacMonnies, 1898)
    mb.add_box(-5.0, 5.0, -3.6, 3.6, 23.6, 25.0, 1, 1, 0.08, win_style=0, material_id=MAT_GRANITE)
    # Chariot body & Winged Victory figure
    mb.add_box(-1.6, 1.6, -1.6, 1.2, 25.0, 26.8, 1, 1, 0.05, win_style=0, material_id=MAT_VERDIGRIS)
    mb.add_cylinder(0.0, -0.3, 26.6, 29.3, 0.52, 0.35, n_sides=8, t_tier=1, c_tier=1, soot=0.04, material_id=MAT_VERDIGRIS)
    # Victory wings
    mb.add_box(-1.7, -0.4, -0.8, 0.0, 27.6, 29.6, 1, 1, 0.04, win_style=0, material_id=MAT_VERDIGRIS)
    mb.add_box(0.4, 1.7, -0.8, 0.0, 27.6, 29.6, 1, 1, 0.04, win_style=0, material_id=MAT_VERDIGRIS)
    # 4 Rearing horses fanning slightly forward (-Z = North toward Plaza)
    for hx in (-2.4, -0.8, 0.8, 2.4):
        mb.add_box(hx - 0.42, hx + 0.42, -3.3, -1.1, 25.0, 27.1, 1, 1, 0.05, win_style=0, material_id=MAT_VERDIGRIS)
        mb.add_box(hx - 0.25, hx + 0.25, -3.6, -2.8, 26.8, 28.0, 1, 1, 0.04, win_style=0, material_id=MAT_VERDIGRIS)
    # Two flanking Winged Herald figures
    for fx in (-4.1, 4.1):
        mb.add_cylinder(fx, 0.2, 25.0, 27.8, 0.46, 0.32, n_sides=8, t_tier=1, c_tier=1, soot=0.05, material_id=MAT_VERDIGRIS)

    return mb.write_glb(
        out_path,
        MAT_LIMESTONE,
        {
            "hero_landmark": "soldiers_sailors_arch_1892",
            "structure_category": "monument_arch",
            "allow_shader_windows": False,
            "fenestration_style": 0,
            "lpc_landmark_id": "LP-00821",
            "doitt_bin": "3347227",
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
        yaw_rad=yaw_rad,
    )


def build_bailey_fountain_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """Bailey Fountain (1932, Swartwout & Savage) — stepped granite pool & bronze sculpture. ZERO WINDOWS."""
    mb = GlbMeshBuilder(default_material=MAT_GRANITE)
    mb.add_cylinder(0.0, 0.0, 0.0, 0.75, 11.2, 10.8, n_sides=16, t_tier=1, c_tier=1, soot=0.08, material_id=MAT_GRANITE)
    mb.add_cylinder(0.0, 0.0, 0.75, 1.35, 9.6, 9.2, n_sides=16, t_tier=1, c_tier=1, soot=0.06, material_id=MAT_GRANITE)
    # Central tiered stone basin + bronze allegorical group
    mb.add_cylinder(0.0, 0.0, 1.35, 2.55, 3.8, 4.6, n_sides=12, t_tier=1, c_tier=1, soot=0.05, material_id=MAT_LIMESTONE)
    mb.add_cylinder(0.0, 0.0, 2.55, 3.9, 1.8, 2.3, n_sides=10, t_tier=1, c_tier=1, soot=0.04, material_id=MAT_VERDIGRIS)
    mb.add_box(-1.6, 1.6, -1.2, 1.2, 3.9, 6.2, 1, 1, 0.04, win_style=0, material_id=MAT_VERDIGRIS)
    mb.add_cylinder(0.0, 0.0, 5.2, 7.1, 0.45, 0.25, n_sides=8, t_tier=1, c_tier=1, soot=0.03, material_id=MAT_VERDIGRIS)
    return mb.write_glb(
        out_path,
        MAT_GRANITE,
        {
            "hero_landmark": "bailey_fountain_1932",
            "structure_category": "monument_fountain",
            "allow_shader_windows": False,
            "fenestration_style": 0,
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
    )


def build_mckim_columns_pavilions_lod3(
    out_path: Path,
    offset_xz: tuple[float, float] = (0.0, 0.0),
    yaw_rad: float = 0.125,
) -> Path:
    """McKim, Mead & White 4 Granite Columns & 2 Domed Pavilions (1894-1901). ZERO WINDOWS."""
    mb = GlbMeshBuilder(default_material=MAT_LIMESTONE)
    # 4 Monumental Fluted Doric Columns with bronze eagles/urns
    for cx in (-18.0, -7.5, 7.5, 18.0):
        mb.add_box(cx - 1.4, cx + 1.4, -1.4, 1.4, 0.0, 2.2, 1, 1, 0.10, win_style=0, material_id=MAT_GRANITE)
        mb.add_cylinder(cx, 0.0, 2.2, 10.6, 0.88, 0.72, n_sides=12, t_tier=1, c_tier=1, soot=0.07, material_id=MAT_LIMESTONE)
        mb.add_box(cx - 1.15, cx + 1.15, -1.15, 1.15, 10.6, 11.4, 1, 1, 0.08, win_style=0, material_id=MAT_LIMESTONE)
        mb.add_cylinder(cx, 0.0, 11.4, 12.6, 0.55, 0.35, n_sides=8, t_tier=1, c_tier=1, soot=0.05, material_id=MAT_VERDIGRIS)
    # 2 Flanking Domed Classical Entrance Pavilions
    for px in (-26.5, 26.5):
        mb.add_box(px - 3.6, px + 3.6, -3.6, 3.6, 0.0, 1.2, 1, 1, 0.10, win_style=0, material_id=MAT_GRANITE)
        for ox in (-2.4, 2.4):
            for oz in (-2.4, 2.4):
                mb.add_cylinder(px + ox, oz, 1.2, 6.2, 0.48, 0.42, n_sides=8, t_tier=1, c_tier=1, soot=0.06, material_id=MAT_LIMESTONE)
        mb.add_box(px - 3.3, px + 3.3, -3.3, 3.3, 6.2, 7.2, 1, 1, 0.08, win_style=0, material_id=MAT_LIMESTONE)
        mb.add_dome(px, 0.0, 7.2, 2.8, 2.6, rings=4, segs=12, t_tier=1, c_tier=1, soot=0.05, material_id=MAT_VERDIGRIS)
    return mb.write_glb(
        out_path,
        MAT_LIMESTONE,
        {
            "hero_landmark": "mckim_columns_pavilions_1901",
            "structure_category": "monument_colonnade",
            "allow_shader_windows": False,
            "fenestration_style": 0,
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
        yaw_rad=yaw_rad,
    )


def build_central_library_lod3(
    out_path: Path,
    offset_xz: tuple[float, float] = (0.0, 0.0),
    yaw_rad: float = 1.02,
) -> Path:
    """
    Brooklyn Public Library Central Library (Githens & Keally, 1941; LP-01963 / BIN 3029665).
    - Stepped granite plaza terrace facing Grand Army Plaza (-Z front)
    - Blank sweeping concave Indiana limestone monument facade (win_style=0 — ZERO apartment windows!)
    - 50-ft tall gilded-bronze sculptural portal screen (mat_gilded_carved_portal_bronze)
    - Splayed Flatbush Ave & Eastern Pkwy open-book wings with 3D limestone fins (win_style=0)
      framing recessed vertical civic glass bays (win_style=6)
    """
    mb = GlbMeshBuilder(default_material=MAT_LIMESTONE)

    # 1. Stepped granite podium terrace & wide ceremonial entry steps facing -Z
    mb.add_box(-40.0, 40.0, -28.0, 26.0, 0.0, 1.9, 1, 1, 0.06, win_style=0, material_id=MAT_GRANITE)
    for st in range(3):
        mb.add_box(-16.0, 16.0, -30.8 + st * 0.9, -28.0, 0.0, 0.65 * (st + 1), 1, 1, 0.07, win_style=0, material_id=MAT_GRANITE)

    # 2. Sweeping concave monumental limestone entrance curve (skip center opening bay i in 4..7 so gilded portal is unoccluded!)
    n_seg = 12
    r_in, r_out = 26.0, 39.0
    z_ctr = 2.0
    for i in range(n_seg):
        if i in (4, 5, 6, 7):
            continue
        a0 = math.radians(-145.0 + i * (110.0 / n_seg))
        a1 = math.radians(-145.0 + (i + 1) * (110.0 / n_seg))
        ix0, iz0 = r_in * math.cos(a0), z_ctr + r_in * math.sin(a0)
        ix1, iz1 = r_in * math.cos(a1), z_ctr + r_in * math.sin(a1)
        ox0, oz0 = r_out * math.cos(a0), z_ctr + r_out * math.sin(a0)
        ox1, oz1 = r_out * math.cos(a1), z_ctr + r_out * math.sin(a1)
        mb.add_quad((ix0, 1.9, iz0), (ix1, 1.9, iz1), (ix1, 20.5, iz1), (ix0, 20.5, iz0), 0, 0, 2.5, 4.5, 1, 1, 0.0, 0.05, 0, material_id=MAT_LIMESTONE)
        mb.add_quad((ox1, 1.9, oz1), (ox0, 1.9, oz0), (ox0, 20.5, oz0), (ox1, 20.5, oz1), 0, 0, 3.0, 4.5, 1, 1, 0.0, 0.06, 0, material_id=MAT_LIMESTONE)
        mb.add_quad((ix0, 20.5, iz0), (ix1, 20.5, iz1), (ox1, 20.5, oz1), (ox0, 20.5, oz0), 0, 0, 2.5, 2.5, 1, 1, 0.0, 0.05, 0, material_id=MAT_ROOF)

    # 3. Monumental Gilded-Bronze Portal Screen & Flanking Carved Limestone Pylons (ZERO apartment windows!)
    mb.add_box(-12.5, -8.5, -26.8, -21.0, 1.9, 25.0, 1, 1, 0.04, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(8.5, 12.5, -26.8, -21.0, 1.9, 25.0, 1, 1, 0.04, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-12.8, 12.8, -27.2, -20.6, 22.8, 25.8, 1, 1, 0.05, win_style=0, material_id=MAT_LIMESTONE)
    # Recessed dark vestibule backdrop behind bronze screen
    mb.add_box(-8.8, 8.8, -24.4, -21.5, 1.9, 22.8, 1, 1, 0.05, win_style=0, material_id=MAT_DARK)
    # 7 Tall vertical gilded-bronze sculptural relief piers + horizontal transom bands (proudly visible!)
    for x_off in (-7.2, -4.8, -2.4, 0.0, 2.4, 4.8, 7.2):
        mb.add_box(x_off - 0.42, x_off + 0.42, -25.6, -24.5, 1.9, 22.6, 1, 1, 0.03, win_style=0, material_id=MAT_GILDED)
    for y_band in (6.5, 11.2, 15.9, 20.6):
        mb.add_box(-8.5, 8.5, -25.7, -24.6, y_band, y_band + 0.62, 1, 1, 0.03, win_style=0, material_id=MAT_GILDED)

    # 4. Two Splayed Open-Book Reading Wings (Flatbush Ave & Eastern Pkwy arms)
    # Recessed dark civic glass window core (win_style=6!) framed by blank limestone piers/fins (win_style=0!)
    mb.add_box(-37.0, -13.0, -18.5, 22.0, 1.9, 19.6, 1, 1, 0.05, win_style=6, include_roof=True, material_id=MAT_DARK)
    mb.add_box(13.0, 37.0, -18.5, 22.0, 1.9, 19.6, 1, 1, 0.05, win_style=6, include_roof=True, material_id=MAT_DARK)
    # Solid limestone wing bases, parapets & rhythmic vertical fluted piers
    for wx0, wx1 in ((-37.4, -12.6), (12.6, 37.4)):
        mb.add_box(wx0, wx1, -18.9, 22.4, 1.9, 4.4, 1, 1, 0.06, win_style=0, include_roof=False, material_id=MAT_LIMESTONE)
        mb.add_box(wx0, wx1, -18.9, 22.4, 18.0, 20.4, 1, 1, 0.06, win_style=0, include_roof=True, material_id=MAT_ROOF)
        for z_fin in (-18.0, -11.5, -5.0, 1.5, 8.0, 14.5, 21.0):
            mb.add_box(wx0 - 0.35, wx0 + 0.9, z_fin - 0.65, z_fin + 0.65, 4.4, 18.0, 1, 1, 0.05, win_style=0, material_id=MAT_LIMESTONE)
            mb.add_box(wx1 - 0.9, wx1 + 0.35, z_fin - 0.65, z_fin + 0.65, 4.4, 18.0, 1, 1, 0.05, win_style=0, material_id=MAT_LIMESTONE)
    # Central rear stacks mass & recessed rooftop clerestory drum (win_style=0)
    mb.add_box(-16.0, 16.0, -2.0, 24.0, 1.9, 22.5, 1, 1, 0.06, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-16.5, 16.5, -2.5, 24.5, 22.5, 23.4, 1, 1, 0.07, win_style=0, material_id=MAT_ROOF)
    mb.add_cylinder(0.0, 10.0, 23.4, 29.2, 8.2, 8.0, n_sides=14, t_tier=1, c_tier=1, soot=0.05, material_id=MAT_LIMESTONE)

    return mb.write_glb(
        out_path,
        MAT_LIMESTONE,
        {
            "hero_landmark": "central_library_1941",
            "structure_category": "civic_art_moderne_monumental",
            "allow_shader_windows": True,
            "fenestration_style": 6,
            "lpc_landmark_id": "LP-01963",
            "doitt_bin": "3029665",
            "bbl": "3011830002",
            "accent_material": MAT_GILDED,
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
        yaw_rad=yaw_rad,
    )


def build_mt_prospect_reservoir_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """Mount Prospect Reservoir (1856-1940) — battered granite berms, gatehouse & standpipe tower. ZERO WINDOWS."""
    mb = GlbMeshBuilder(default_material=MAT_GRANITE)
    mb.add_box(-44.0, 44.0, 26.0, 36.0, 0.0, 6.4, 2, 2, 0.10, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(-44.0, 44.0, -36.0, -26.0, 0.0, 6.4, 2, 2, 0.10, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(-44.0, -34.0, -26.0, 26.0, 0.0, 6.4, 2, 2, 0.10, win_style=0, material_id=MAT_GRANITE)
    mb.add_box(34.0, 44.0, -26.0, 26.0, 0.0, 6.4, 2, 2, 0.10, win_style=0, material_id=MAT_GRANITE)
    # Stone north gatehouse
    mb.add_box(-5.5, 5.5, 25.0, 32.0, 6.4, 13.8, 2, 2, 0.08, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-6.0, 6.0, 24.5, 32.5, 13.8, 14.7, 2, 2, 0.09, win_style=0, material_id=MAT_GRANITE)
    # Mount Prospect Standpipe Tower (NW corner, 37.5 m tall) with corbeled crown & conical roof
    tx, tz = -39.0, 29.5
    mb.add_cylinder(tx, tz, 6.4, 31.4, 4.7, 3.9, n_sides=12, t_tier=2, c_tier=2, soot=0.12, cap_top=False, material_id=MAT_BRICK)
    mb.add_cylinder(tx, tz, 31.4, 32.8, 4.4, 4.4, n_sides=12, t_tier=2, c_tier=2, soot=0.10, cap_top=True, material_id=MAT_GRANITE)
    for i in range(12):
        a0 = 2.0 * math.pi * i / 12
        a1 = 2.0 * math.pi * (i + 1) / 12
        mb.add_tri(
            (tx + 4.2 * math.cos(a0), 32.8, tz + 4.2 * math.sin(a0)),
            (tx + 4.2 * math.cos(a1), 32.8, tz + 4.2 * math.sin(a1)),
            (tx, 37.5, tz),
            (0, 0), (1, 0), (0.5, 1), 2, 2, 0.0, 0.08, win_style=0, material_id=MAT_VERDIGRIS,
        )
    return mb.write_glb(
        out_path,
        MAT_GRANITE,
        {
            "hero_landmark": "mt_prospect_reservoir_1856_1940",
            "structure_category": "infrastructure_reservoir",
            "allow_shader_windows": False,
            "fenestration_style": 0,
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
    )


def build_ps61_bronx_lod3(out_path: Path, offset_xz: tuple[float, float] = (0.0, 0.0)) -> Path:
    """P.S. 061 Francisco Oller (Bronx BIN 2009865, C.B.J. Snyder, 1921, 5 fl) — Collegiate Gothic H-plan."""
    mb = GlbMeshBuilder(default_material=MAT_BRICK)
    # Rusticated limestone ground base (win_style=0)
    mb.add_box(-23.2, 23.2, -7.2, 7.2, 0.0, 3.6, 1, 1, 0.10, win_style=0, include_roof=False, material_id=MAT_LIMESTONE)
    mb.add_box(-23.2, -10.8, -15.2, 15.2, 0.0, 3.6, 1, 1, 0.10, win_style=0, include_roof=False, material_id=MAT_LIMESTONE)
    mb.add_box(10.8, 23.2, -15.2, 15.2, 0.0, 3.6, 1, 1, 0.10, win_style=0, include_roof=False, material_id=MAT_LIMESTONE)
    # Red-brick Collegiate Gothic classroom wings (win_style=6!)
    mb.add_box(-23.0, 23.0, -7.0, 7.0, 3.6, 21.0, 1, 1, 0.14, win_style=6, material_id=MAT_BRICK)
    mb.add_box(-23.0, -11.0, -15.0, 15.0, 3.6, 21.8, 1, 1, 0.14, win_style=6, material_id=MAT_BRICK)
    mb.add_box(11.0, 23.0, -15.0, 15.0, 3.6, 21.8, 1, 1, 0.14, win_style=6, material_id=MAT_BRICK)
    # Limestone string course, crenellated gable parapets & central entrance pavilion (win_style=0)
    mb.add_box(-23.4, 23.4, -7.4, 7.4, 20.6, 21.5, 1, 1, 0.10, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-6.0, 6.0, 6.5, 9.8, 0.0, 24.6, 1, 1, 0.10, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(-3.2, 3.2, 9.7, 10.0, 0.0, 5.2, 1, 1, 0.08, win_style=0, material_id=MAT_DARK)
    mb.add_box(-23.4, -10.6, 13.8, 15.5, 21.8, 24.0, 1, 1, 0.11, win_style=0, material_id=MAT_LIMESTONE)
    mb.add_box(10.6, 23.4, 13.8, 15.5, 21.8, 24.0, 1, 1, 0.11, win_style=0, material_id=MAT_LIMESTONE)
    # Central rooftop clock/stair turret (win_style=0)
    mb.add_box(-3.6, 3.6, -3.6, 3.6, 21.0, 26.2, 1, 1, 0.10, win_style=0, material_id=MAT_BRICK)
    mb.add_box(-3.9, 3.9, -3.9, 3.9, 25.4, 26.5, 1, 1, 0.10, win_style=0, material_id=MAT_LIMESTONE)
    return mb.write_glb(
        out_path,
        MAT_BRICK,
        {
            "hero_landmark": "ps61_francisco_oller_bronx_1921",
            "structure_category": "civic_collegiate_gothic",
            "allow_shader_windows": True,
            "fenestration_style": 6,
            "bbl": "2029390045",
            "bin": "2009865",
            "triangles": mb.triangle_count,
        },
        offset_xz=offset_xz,
    )
