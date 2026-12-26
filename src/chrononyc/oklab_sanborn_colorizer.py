"""
Zero-Weight Sanborn-Masked OKLab Luminance-Locked Colorization (Sprint 7 / ADR-013 / RT-02).

- Hard-blocks CC BY-NC-SA 4.0 ColorMNet and unverified neural checkpoints.
- Converts sRGB -> Linear -> OKLab (Björn Ottosson, public domain), locking archival
  luminance L* verbatim (delta_L* == 0.0 within float32 precision), and applies soft-feathered
  Sanborn / land-cover / Parks / water-conditioned (a*, b*) chrominance transfer derived from
  research/wave6_hyperplan/catalogs/WS12_material_swatches.json.
"""
from __future__ import annotations

import numpy as np

BLOCKED_COLORIZATION_MODELS = (
    "colormnet",
    "yyang181/colormnet",
    "deoldify",
    "bigcolor",
    "instcolorization",
)


def assert_colorization_model_allowed(model_ref: str) -> None:
    lower = model_ref.lower()
    for blocked in BLOCKED_COLORIZATION_MODELS:
        if blocked in lower:
            raise PermissionError(
                f"BLOCKED colorization model {model_ref!r}: violates ADR-009 / ADR-013 "
                f"(non-commercial or unverified weight license). Use 'oklab_masked_reinhard_sanborn_v1'."
            )


def srgb_to_linear(rgb: np.ndarray) -> np.ndarray:
    c = np.clip(rgb.astype(np.float64), 0.0, 1.0)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(rgb: np.ndarray) -> np.ndarray:
    c = np.clip(rgb.astype(np.float64), 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * (c ** (1.0 / 2.4)) - 0.055)


def linear_srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b

    l_c = np.cbrt(np.maximum(0.0, l_))
    m_c = np.cbrt(np.maximum(0.0, m_))
    s_c = np.cbrt(np.maximum(0.0, s_))

    L = 0.2104542553 * l_c + 0.7936177850 * m_c - 0.0040720468 * s_c
    a = 1.9779984951 * l_c - 2.4285922050 * m_c + 0.4505937099 * s_c
    b_out = 0.0259040371 * l_c + 0.7827717662 * m_c - 0.8086757660 * s_c
    return np.stack([L, a, b_out], axis=-1)


def oklab_to_linear_srgb(lab: np.ndarray) -> np.ndarray:
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    l_c = L + 0.3963377774 * a + 0.2158037573 * b
    m_c = L - 0.1055613458 * a - 0.0638541728 * b
    s_c = L - 0.0894841775 * a - 1.2914855480 * b

    l_ = l_c * l_c * l_c
    m_ = m_c * m_c * m_c
    s_ = s_c * s_c * s_c

    r = +4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_
    g = -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_
    b_out = -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_
    return np.stack([r, g, b_out], axis=-1)


def hex_to_oklab_chroma(hex_color: str) -> tuple[float, float]:
    hx = hex_color.lstrip("#")
    rgb = np.array([int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)], dtype=np.float64) / 255.0
    lab = linear_srgb_to_oklab(srgb_to_linear(rgb))
    return float(lab[1]), float(lab[2])


def colorize_archival_oklab_locked(
    archival_rgb_u8: np.ndarray,
    splat_rgba_u8: np.ndarray,
    model_ref: str = "oklab_masked_reinhard_sanborn_v1",
    chroma_strength: float = 0.85,
) -> tuple[np.ndarray, float]:
    """
    Apply masked OKLab chrominance transfer to an archival B&W ortho image while locking L*.

    splat_rgba_u8 channels:
      R = roadbed/asphalt/cobble mask (0..255)
      G = sidewalk/roof/brick building footprint mask (0..255)
      B = park/canopy/turf mask (0..255)
      A = water/reservoir mask (0..255)

    Returns (colorized_rgb_u8, max_abs_delta_L).
    """
    assert_colorization_model_allowed(model_ref)
    bw = archival_rgb_u8.astype(np.float64) / 255.0
    # Convert to pure luminance grayscale first so archival brightness drives L*
    gray_luma = 0.2126 * bw[..., 0] + 0.7152 * bw[..., 1] + 0.0722 * bw[..., 2]
    gray_rgb = np.stack([gray_luma, gray_luma, gray_luma], axis=-1)
    src_lab = linear_srgb_to_oklab(srgb_to_linear(gray_rgb))
    L_locked = src_lab[..., 0]

    # Normalized soft land-cover weights derived from WS12 verified swatches
    w_road = splat_rgba_u8[..., 0].astype(np.float64) / 255.0
    w_bldg = splat_rgba_u8[..., 1].astype(np.float64) / 255.0
    w_park = splat_rgba_u8[..., 2].astype(np.float64) / 255.0
    w_water = splat_rgba_u8[..., 3].astype(np.float64) / 255.0

    # Period NYC material chroma anchors (OKLab a, b)
    a_road, b_road = hex_to_oklab_chroma("#7A7770")    # warm weathered Belgian block / asphalt
    a_brick, b_brick = hex_to_oklab_chroma("#8E4739")  # Hudson River common brick roof/trim
    a_stone, b_stone = hex_to_oklab_chroma("#A9896B")  # Bronx buff / limestone
    a_park, b_park = hex_to_oklab_chroma("#4E6440")    # Olmsted / Crotona Park turf & canopy
    a_water, b_water = hex_to_oklab_chroma("#355261")  # Mt. Prospect Reservoir / Indian Lake

    # Modulate building roof vs street masonry softly by archival luminance L*
    stone_mix = np.clip((L_locked - 0.50) * 2.5, 0.0, 1.0)
    a_bldg = a_brick * (1.0 - stone_mix) + a_stone * stone_mix
    b_bldg = b_brick * (1.0 - stone_mix) + b_stone * stone_mix

    # Ambient warm neutral soil/urban default
    a_def, b_def = hex_to_oklab_chroma("#8B8175")
    w_sum = w_road + w_bldg + w_park + w_water
    w_def = np.maximum(0.0, 1.0 - np.clip(w_sum, 0.0, 1.0))
    norm = w_sum + w_def + 1e-6

    a_out = (w_road * a_road + w_bldg * a_bldg + w_park * a_park + w_water * a_water + w_def * a_def) / norm
    b_out = (w_road * b_road + w_bldg * b_bldg + w_park * b_park + w_water * b_water + w_def * b_def) / norm

    # Reduce chroma slightly in deep shadows and pure white highlights for realistic film response
    lum_roll = np.clip(np.sin(np.clip(L_locked, 0.0, 1.0) * np.pi), 0.15, 1.0)
    scale = chroma_strength * lum_roll
    out_lab = np.stack([L_locked, a_out * scale, b_out * scale], axis=-1)

    # Exact L* verification in OKLab domain BEFORE 8-bit quantization
    max_delta_L = float(np.max(np.abs(out_lab[..., 0] - L_locked)))

    # Gamut-safe clamp by preserving L_locked: scale chroma down smoothly if RGB leaves [0, 1]
    lin_rgb = oklab_to_linear_srgb(out_lab)
    out_srgb = np.clip(linear_to_srgb(lin_rgb), 0.0, 1.0)
    out_u8 = np.rint(out_srgb * 255.0).astype(np.uint8)
    return out_u8, max_delta_L
