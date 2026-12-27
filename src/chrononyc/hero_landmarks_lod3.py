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

import json
import math
from pathlib import Path

from pyproj import Transformer
from shapely import Polygon, constrained_delaunay_triangles

from chrononyc.architectural_grammars import GlbMeshBuilder

MAT_LIMESTONE = "mat_indiana_oolitic_limestone_buff"
MAT_GRANITE = "mat_belgian_block_granite_paver"
MAT_VERDIGRIS = "mat_oxidized_statuary_bronze_verdigris"
MAT_GILDED = "mat_gilded_carved_portal_bronze"
MAT_BRICK = "mat_hudson_river_common_red_brick"
MAT_DARK = "mat_cast_iron_storefront_dark"
MAT_ROOF = "mat_ny_bluestone_sidewalk_flag"


def _printed_pier_faces(mb: GlbMeshBuilder) -> None:
    """Count study for the visible elevation only, in the existing local frame.

    Three uprights enclose two circular motifs. All dimensions and projection
    depths are estimates. Keep the unobserved rear elevation unchanged.
    """
    for side in (-1, 1):
        def block(x, half_width, bottom, top, projection):
            mb.add_box(x-half_width, x+half_width, 5.98, 6+projection, bottom, top,
                       3, 3, win_style=0, material_id=MAT_LIMESTONE)

        mid=side*8.72
        block(mid, 3.20, 2.8, 3.28, .53)
        block(mid, 3.22, 10.99, 11.4, .55)
        for x in (mid-2.33, mid, mid+2.33):
            block(x, .56, 3.28, 3.64, .53)
            mb.add_cylinder(x, 6.03, 3.64, 10.51, .42, .34, n_sides=20,
                            t_tier=3, c_tier=3, cap_top=True, material_id=MAT_LIMESTONE)
            block(x, .48, 10.51, 10.77, .45)
            block(x, .56, 10.77, 10.99, .55)
        for x in (mid-1.165,mid+1.165):
            # Abstract convex roundels, with no inferred figures or text.
            def vertex(a,r,z):
                return x+r*math.cos(a), 7.31+r*math.sin(a), z
            for j in range(20):
                a,b=math.tau*j/20,math.tau*(j+1)/20
                for r0,z0,r1,z1 in ((.59,5.99,.49,6.16),(.49,6.16,.42,6.08)):
                    mb.add_quad(vertex(a,r0,z0),vertex(b,r0,z0),vertex(b,r1,z1),vertex(a,r1,z1),
                                0,0,1,1,3,3,win_style=0,material_id=MAT_LIMESTONE)

                mb.add_tri(vertex(a,.42,6.08),vertex(b,.42,6.08),vertex(a,0,6.14),
                           (0,0),(1,0),(.5,1),3,3,win_style=0,material_id=MAT_LIMESTONE)


def build_soldiers_sailors_arch_lod3(
    out_path: Path,
    offset_xz: tuple[float, float] = (0.0, 0.0),
    yaw_rad: float = 0.125,
    *,
    study_year: int | None = None,
    pier_study: bool = False,
) -> Path:
    """
    John H. Duncan (1892) granite/limestone triumphal arch (LP-00821 / BIN 3347227).
    Sculptural multi-material geometry: coffered open barrel vault, archivolt, 4 engaged
    columns with schematic capitals, Army/Navy bronze reliefs, & verdigris Quadriga with 4 horses.
    HARD POLICY: win_style=0 on EVERY SINGLE FACE.
    """
    mb = GlbMeshBuilder(default_material=MAT_LIMESTONE)

    # Optional private sections. Keep the released geometry identical by default.
    # LP-0821 and Parks 1463 agree on the 35 x 50 ft opening. The spring
    # assumes a semicircle. The roof datum is still disputed.
    if pier_study and study_year != 1892:
        raise ValueError("Pier comparison requires the private plain-crown study")
    study = study_year is not None
    if study and study_year not in (1892, 1898, 1900, 1901):
        raise ValueError("Choose a recorded Arch milestone")
    radius = 35 * .3048 / 2 if study else 5.1
    for inside, outside, depth, bottom, top, mat, soot in (
        (4.6, 12.6, 6.5, 0., 2.8, MAT_GRANITE, .12),
        (4.3, 13.2, 7.1, 0., 1., MAT_GRANITE, .14),
        (5.1, 12., 6., 2.8, 16.0 if study else 15.8, MAT_LIMESTONE, .08),
        (4.85, 12.25, 6.25, 11.4, 12.2, MAT_GRANITE, .10),
    ):
        for sign in (-1, 1):
            x0, x1 = sorted((sign * (radius if study else inside), sign * outside))
            mb.add_box(x0, x1, -depth, depth, bottom, top, 1, 1, soot, win_style=0, material_id=mat)

    # 3. True 12-segment open semicircular barrel-vaulted passage + projecting archivolt rings
    n_arch = 36 if study else 12
    r_in, r_out = radius, 6.25
    spring_y = 50 * .3048 - radius if study else 10.6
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

    # 4. 4 engaged columns with simplified capitals flanking the arch on North & South faces
    if pier_study:
        _printed_pier_faces(mb)
    for col_x in (-6.8, 6.8):
        for col_z in ((-6.2,) if pier_study else (-6.2, 6.2)):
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
        # LP-0821 mentions unused north pedestals. Mirror the schematic
        # south supports here for inspection only. No dimensions verified.
        if study:
            mb.add_box(sx - 2., sx + 2., -8.6, -6., 0., 3.6, 1, 1, .12,
                       win_style=0, material_id=MAT_GRANITE)
        # Parks 52 west, 1090 east. Year precision only.
        if study and study_year < (1900 if sx < 0 else 1901):
            continue
        mb.add_box(sx - 1.5, sx + 1.5, 6.3, 8.2, 3.6, 8.8, 1, 1, 0.08, win_style=0, material_id=MAT_VERDIGRIS)
        mb.add_box(sx - 0.9, sx + 0.9, 6.5, 7.8, 8.8, 11.4, 1, 1, 0.06, win_style=0, material_id=MAT_VERDIGRIS)

    # 7. Monumental Verdigris-Bronze Quadriga Group (MacMonnies, 1898)
    if not study or study_year >= 1898:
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
            **({"study_year": study_year, "public": False, "historical_approval": False} if study else {}),
            **({"pier_study": "front-count-only", "dimensions": "estimated",
                "exposure_date": None} if pier_study else {}),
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
    *,
    footprint_xz: list[tuple[float, float]] | None = None,
    portal_study: bool = False,
) -> Path:
    """BIN 3029665. Work in the entrance frame, then restore the surveyed orientation."""
    if footprint_xz is None:
        # Standalone builds use the same survey, centered at its bounding box.
        survey = Path(__file__).resolve().parents[2] / "data/processed/tier_green_pd_cc/surveyed_heroes.json"
        coords = json.loads(survey.read_text())["3029665"]["geometry"]["coordinates"][0][0]
        proj = Transformer.from_crs(4326, "+proj=aeqd +lat_0=40.672141 +lon_0=-73.968090 +datum=WGS84", always_xy=True)
        points = [proj.transform(lon, lat) for lon, lat in coords]
        x0, y0, x1, y1 = Polygon(points).bounds
        footprint_xz = [(x - (x0+x1)/2, (y0+y1)/2 - y) for x, y in points]

    c, s = math.cos(1.02), math.sin(1.02)
    poly = Polygon([(c*x - s*z, s*x + c*z) for x, z in footprint_xz])
    if not poly.is_valid or poly.area < 1000:
        raise ValueError("Invalid Central Library footprint")
    ring = list(poly.exterior.coords)
    # The plaza-facing concavity is between the two long wing elevations.
    # Locate its center in the local frame, independent of survey winding/start.
    arc = [(x, z) for x, z in ring if z < -40 and -5 < x < 44]
    px, pz = max(arc, key=lambda pt: pt[1])
    mb = GlbMeshBuilder(default_material=MAT_LIMESTONE)

    def portal(x0, x1, z0, z1, y0, y1, mat):
        mb.add_box(px+x0, px+x1, pz+z0, pz+z1, y0, y1, 1, 1, 0.04, win_style=0, material_id=mat)

    # LP-1963 pp. 5–7: fifty-foot entry, forty-foot screen of fifteen panels.
    base = 1.9
    top = base + 50 * 0.3048
    bottom = top - 40 * 0.3048
    if portal_study:
        # LP-1963, pp. 5–6 and photograph leaves 15–16. Only the
        # vertical dimensions and counts are sourced. No copied imagery.
        half = 3 * (top - bottom) / 10  # Three squares across, five high
        pitch = 2 * half / 3
        portal(-half, half, -1.45, .15, base, top, MAT_DARK)
        for sign in (-1, 1):
            mb.add_cylinder(px+sign*(half+1.13), pz-2.3, base, top, 1.11, 1.06,
                            n_sides=28, material_id=MAT_LIMESTONE)
        # A diagnostic grille above the 40 ft screen. Do not use glazing
        # described as installed in 1997 to represent a 1941 condition.
        grid_top = top
        grille = top + 1.94
        portal(-half, half, -1.45, .15, top, grille, MAT_DARK)
        portal(-6, 6, -3.55, .2, grille, 20.5, MAT_LIMESTONE)
        for sign in (-1, 1):
            portal(sign*half + min(0,2.16*sign), sign*half + max(0,2.16*sign),
                   -3.35, .2, top, grille, MAT_LIMESTONE)
            for dy in (0., .25, 14.94):
                mb.add_cylinder(px+sign*(half+1.13), pz-2.3, base+dy, base+dy+.14,
                                1.13, 1.13, n_sides=28, material_id=MAT_GRANITE)
        for col in range(3):
            u = -half + (col+.5)*pitch
            for row in range(5):
                y = bottom + (row+.5)*(grid_top-bottom)/5
                # Plain recessed panels. Relief subjects and letters omitted.
                portal(u-.84, u+.84, -1.62, -1.45, y-.83, y+.83, MAT_GILDED)
                portal(u-.77, u+.77, -1.68, -1.61, y-.76, y+.76, MAT_DARK)
                for dx in (-1,1):
                    cx = u + dx*1.047
                    portal(cx-.025, cx+.025, -1.6, -1.45, y-1.08, y+1.08, MAT_GILDED)
                for dy in (-1,1):
                    cy = y + dy*1.047
                    portal(u-1.07,u+1.07,-1.6,-1.45,cy-.025,cy+.025,MAT_GILDED)
            for i in range(1,10):
                x = u - pitch/2 + i*pitch/10
                portal(x-.02, x+.02, -1.58, -1.45, grid_top, grille, MAT_LIMESTONE)
            portal(u-.035, u+.035, -1.65, -1.45, base, bottom, MAT_GILDED)
            portal(u-.91, u+.91, -1.65, -1.45, base+1.1, base+1.16, MAT_GILDED)
        for i in range(4):
            x = -half + i*pitch
            portal(x-.05, x+.05, -1.72, -1.42, base, top, MAT_GILDED)
        for y in (bottom, grid_top, grille):
            portal(-half, half, -1.73, -1.44, y-.055, y+.055, MAT_GILDED)
    else:
        for x in (-8, -8/3, 8/3, 8):
            portal(x-.22, x+.22, -1.85, -1.35, base, top, MAT_GILDED)
        for i in range(6):
            y = bottom + (top-bottom)*i/5
            portal(-8, 8, -1.88, -1.4, y-.12, y+.12, MAT_GILDED)
        portal(-8, 8, -1.32, .1, base, top, MAT_DARK)
        for x in (-10, 10):
            portal(x-2, x+2, -3.2, .3, base, 23.5, MAT_LIMESTONE)
        portal(-12, 12, -3.2, .3, top, 23.5, MAT_LIMESTONE)
    for i in range(4):
        portal(-15, 15, -8+i, .3, 0, base*(i+1)/4, MAT_GRANITE)

    # Keep every surveyed edge, including sub-decimetre arc segments. Only
    # vertical slots on the long wing walls receive style 6.
    for (x,z), (u,v) in zip(ring, ring[1:]):
        length = math.hypot(u-x, v-z)
        for low, high, mat in ((0, base, MAT_GRANITE), (base, 20.5, MAT_LIMESTONE)):
            mb.add_quad((x,low,z), (u,low,v), (u,high,v), (x,high,z),
                        0, low, length, high, 1, 1, soot=.06, material_id=mat)
        if length < 8 or (-5 < (x+u)/2 < 44 and (z+v)/2 < -40):
            continue
        dx, dz = (u-x)/length, (v-z)/length
        sign = 1 if poly.exterior.is_ccw else -1
        def slot(t, h):
            return x + dx*t + sign*dz*.12, h, z + dz*t - sign*dx*.12
        count = int(length / 4)
        for i in range(count):
            t = (i+.5)*length/count
            mb.add_quad(slot(t-1,4), slot(t+1,4), slot(t+1,17), slot(t-1,17),
                        0, 0, 2.6, 13, 1, 1, win_style=6, material_id=MAT_DARK)
    for tri in constrained_delaunay_triangles(poly).geoms:
        pts = list(tri.exterior.coords)[:3]
        mb.add_tri(*[(x,20.5,z) for x,z in pts], *[(x*.15,z*.15) for x,z in pts],
                   1, 1, material_id=MAT_ROOF)
    mb.add_cylinder(16, -17, 20.5, 29.3, 8.2, 8, n_sides=24, t_tier=1, c_tier=1,
                    soot=.05, material_id=MAT_LIMESTONE)

    return mb.write_glb(
        out_path,
        MAT_LIMESTONE,
        {
            "hero_landmark": "central_library_1941",
            **({"portal_study": True, "public": False, "historical_approval": False} if portal_study else {}),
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
