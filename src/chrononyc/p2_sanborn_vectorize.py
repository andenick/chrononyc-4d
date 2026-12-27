"""
P2 Sanborn SamGeo (SAM 2) + Tiled 768x768 Gemini VLM Feist Vectorization Pipeline.

Enforces:
- US Sanborn copyright cutoff (<=1930 PD in 2026; <=1931 PD on 2027-01-01)
- Feist (499 U.S. 340) factual-vector-only extraction for post-cutoff plates
- Mirror exclusions (Princeton NJ-only, Richmond CC-BY-NC, ColorMNet)
- Anti-defamation check blocking unattributed 'arson' text
- Lazy GPU imports for SamGeo2 / CUDA sm_120 and env-only GEMINI_API_KEY
"""
from __future__ import annotations

import base64
import json
import os
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import requests

from chrononyc.iiif_nypl_allmaps_ingestor import validate_mirror_url_allowed
from chrononyc.license_firewall import evaluate_asset_export, evaluate_sanborn_sheet

FEIST_ALLOWED_FIELDS: frozenset[str] = frozenset(
    {
        "footprint_wgs84",
        "stories",
        "construction_material",
        "street_address",
        "building_use",
        "pub_year",
        "plate_id",
        "tile_id",
    }
)


@dataclass(frozen=True)
class SanbornPlateSpec:
    plate_id: str
    pilot_slug: str
    pub_year: int
    source_url: str
    bounds_wgs84: tuple[float, float, float, float]  # (west, south, east, north)
    license_tier: str = "public_domain_cc0"


def enforce_sanborn_vectorization_policy(
    spec: SanbornPlateSpec,
    save_raster_to_public: bool,
    as_of: date | None = None,
) -> dict[str, Any]:
    """Validate mirror allowlist, Sanborn PD rollover cutoff, and Feist extraction mode."""
    if not validate_mirror_url_allowed(spec.source_url):
        raise PermissionError(f"Blocked mirror/source URL for Sanborn plate {spec.plate_id}: {spec.source_url}")

    mode = "raster_redistribution" if save_raster_to_public else "feist_factual_vectors_only"
    decision = evaluate_sanborn_sheet(spec.pub_year, mode, as_of=as_of)
    raster_decision = evaluate_sanborn_sheet(spec.pub_year, "raster_redistribution", as_of=as_of)

    if save_raster_to_public and not decision.export_allowed_public_tiles:
        raise PermissionError(
            f"Sanborn {spec.plate_id} ({spec.pub_year}) raster export blocked as of {(as_of or date.today()).isoformat()}: {decision.reason}"
        )

    return {
        "plate_id": spec.plate_id,
        "pilot_slug": spec.pilot_slug,
        "pub_year": spec.pub_year,
        "as_of": (as_of or date.today()).isoformat(),
        "extraction_mode": mode,
        "tier": decision.tier,
        "export_allowed_public_tiles": decision.export_allowed_public_tiles,
        "raster_redistribution_allowed": raster_decision.export_allowed_public_tiles,
        "feist_facts_only": not raster_decision.export_allowed_public_tiles,
        "reason": decision.reason,
    }


def slice_sanborn_plate_tiles(
    image_size: tuple[int, int],
    bounds_wgs84: tuple[float, float, float, float],
    tile_size: int = 768,
    overlap: int = 96,
) -> list[dict[str, Any]]:
    """Build deterministic overlapping 768x768 tile grid with pixel & WGS84 bboxes."""
    width, height = image_size
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid image size: {image_size}")
    if tile_size <= 0 or not (0 <= overlap < tile_size):
        raise ValueError(f"Invalid tile_size={tile_size} / overlap={overlap}")

    west, south, east, north = bounds_wgs84
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError("Expected ordered WGS84 plate bounds")
    step = tile_size - overlap
    tiles: list[dict[str, Any]] = []

    def _starts(total: int) -> list[int]:
        if total <= tile_size:
            return [0]
        pts = list(range(0, max(1, total - tile_size + 1), step))
        if pts[-1] + tile_size < total:
            pts.append(total - tile_size)
        return pts

    xs = _starts(width)
    ys = _starts(height)
    for row_i, y0 in enumerate(ys):
        y1 = min(height, y0 + tile_size)
        for col_i, x0 in enumerate(xs):
            x1 = min(width, x0 + tile_size)
            tw = west + (x0 / width) * (east - west)
            te = west + (x1 / width) * (east - west)
            tn = north - (y0 / height) * (north - south)
            ts = north - (y1 / height) * (north - south)
            tiles.append(
                {
                    "tile_id": f"r{row_i:02d}_c{col_i:02d}",
                    "pixel_box": [x0, y0, x1, y1],
                    "width_px": x1 - x0,
                    "height_px": y1 - y0,
                    "bounds_wgs84": [round(tw, 7), round(ts, 7), round(te, 7), round(tn, 7)],
                }
            )
    return tiles


def sanitize_feist_vlm_extractions(
    records: list[dict[str, Any]],
    spec: SanbornPlateSpec,
    as_of: date | None = None,
) -> list[dict[str, Any]]:
    """Strip non-factual/image payloads under Feist (499 U.S. 340) and enforce license/defamation firewall."""
    policy = enforce_sanborn_vectorization_policy(spec, save_raster_to_public=False, as_of=as_of)
    sanitized: list[dict[str, Any]] = []
    for raw in records:
        filtered = {k: raw[k] for k in raw if k in FEIST_ALLOWED_FIELDS}
        filtered["pub_year"] = spec.pub_year
        filtered["plate_id"] = spec.plate_id
        # Run anti-defamation & ML component firewall on every extracted record
        check_tier = "public_domain_cc0" if policy["export_allowed_public_tiles"] else "copyrighted_reference_only"
        decision = evaluate_asset_export(check_tier, ["sam2", "gemini_vlm"], json.dumps(filtered))
        if not decision.export_allowed_public_tiles:
            raise PermissionError(f"Sanborn extraction blocked by firewall ({spec.plate_id}): {decision.reason}")
        filtered["feist_facts_only"] = policy["feist_facts_only"]
        filtered["raster_redistribution_allowed"] = policy["raster_redistribution_allowed"]
        sanitized.append(filtered)
    return sanitized


def probe_loc_sanborn_iiif(
    collection_url: str = "https://www.loc.gov/collections/sanborn-maps/?fo=json",
    timeout: int = 12,
) -> dict[str, Any]:
    """Probe LOC Sanborn IIIF collection endpoint gracefully (survives HTTP 520/503 outages)."""
    try:
        resp = requests.get(
            collection_url,
            headers={"User-Agent": "ChronoNYC-4D-P2/1.0 (Sanborn PD rollover check)"},
            timeout=timeout,
        )
        ok = resp.status_code == 200
        return {
            "url": collection_url,
            "http_status": resp.status_code,
            "reachable": ok,
            "fallback_recommended": None if ok else "Use NYPL IIIF v3 mirrors in WS16_iiif_mirrors_manifest.json",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "url": collection_url,
            "http_status": None,
            "reachable": False,
            "error": f"{type(exc).__name__}: {exc}",
            "fallback_recommended": "Use NYPL IIIF v3 mirrors in WS16_iiif_mirrors_manifest.json",
        }


def _check_samgeo_gpu(allow_cpu: bool = False) -> dict[str, Any]:
    import torch  # lazy import so CPU-only CI/devbox tests never fail
    from samgeo import SamGeo2  # noqa: F401

    if torch.cuda.is_available():
        cap = torch.cuda.get_device_capability()
        return {"device": torch.cuda.get_device_name(0), "capability": list(cap), "is_blackwell_sm120": cap == (12, 0)}
    if not allow_cpu:
        raise RuntimeError("CUDA GPU not detected for SamGeo2; run on hamtaro RTX 5090 (sm_120) or pass allow_cpu=True.")
    return {"device": "cpu", "capability": None, "is_blackwell_sm120": False}


def _call_gemini_vlm_tile(image_crop_bytes: bytes, tile_meta: dict[str, Any], spec: SanbornPlateSpec) -> list[dict[str, Any]]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is required for --backend gemini_vlm.")
    prompt = (
        "Extract ONLY factual building footprints and attributes visible on this Sanborn map tile as a JSON array "
        "of objects with keys: footprint_wgs84, stories, construction_material, street_address, building_use. "
        f"Tile WGS84 bounds [west, south, east, north]: {tile_meta['bounds_wgs84']}. "
        "Do NOT reproduce raster imagery or speculate on fires/causes."
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/png", "data": base64.b64encode(image_crop_bytes).decode("ascii")}},
                ]
            }
        ],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    resp = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
    parsed = json.loads(text)
    if not isinstance(parsed, list):
        return []
    for item in parsed:
        if isinstance(item, dict):
            item["tile_id"] = tile_meta["tile_id"]
    return [x for x in parsed if isinstance(x, dict)]


def run_sanborn_vectorize(
    spec: SanbornPlateSpec,
    image_size: tuple[int, int],
    out_path: Path,
    backend: str = "cpu_dry_run",
    image_path: Path | None = None,
    save_raster_to_public: bool = False,
    allow_cpu: bool = False,
    as_of: date | None = None,
    sample_records: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Execute or dry-run the Sanborn SamGeo2 + 768x768 VLM Feist vectorization pipeline."""
    if backend not in ("cpu_dry_run", "samgeo2", "gemini_vlm"):
        raise ValueError(f"Unsupported backend '{backend}'")

    if (backend != "cpu_dry_run" or save_raster_to_public) and as_of and as_of > date.today():
        raise PermissionError("Future cutoff simulations are limited to facts-only dry runs")
    policy = enforce_sanborn_vectorization_policy(spec, save_raster_to_public=save_raster_to_public, as_of=as_of)
    if backend != "cpu_dry_run":
        if image_path is None or not Path(image_path).is_file():
            raise FileNotFoundError(f"image_path is required for {backend}")
        from PIL import Image
        with Image.open(image_path) as im:
            image_size = im.size
        out_path.parent.mkdir(parents=True, exist_ok=True)
    tiles = slice_sanborn_plate_tiles(image_size, spec.bounds_wgs84, tile_size=768, overlap=96)
    gpu_info: dict[str, Any] | None = None
    raw_records: list[dict[str, Any]] = list(sample_records or [])
    vec_out = None
    if backend == "samgeo2":
        gpu_info = _check_samgeo_gpu(allow_cpu=allow_cpu)
        from samgeo import SamGeo2

        sam = SamGeo2(model_id="sam2-hiera-large", automatic=True)
        vec_out = out_path.with_suffix(".gpkg")
        # Vectorize only the segmentation mask, never the source sheet.
        with tempfile.TemporaryDirectory(prefix="chrononyc_sam_") as tmp:
            mask = str(Path(tmp) / "labels.tif")
            sam.generate(str(image_path), output=mask, unique=True)
            sam.raster_to_vector(mask, str(vec_out))
        if not vec_out.is_file() or not vec_out.stat().st_size:
            raise RuntimeError("SamGeo2 produced no GeoPackage")
    elif backend == "gemini_vlm":
        import io

        with Image.open(image_path) as im:
            for tile in tiles:
                x0, y0, x1, y1 = tile["pixel_box"]
                buf = io.BytesIO()
                im.crop((x0, y0, x1, y1)).save(buf, format="PNG")
                raw_records.extend(_call_gemini_vlm_tile(buf.getvalue(), tile, spec))

    extractions = sanitize_feist_vlm_extractions(raw_records, spec, as_of=as_of)
    result = {
        "policy": policy,
        "backend": backend,
        "gpu_info": gpu_info,
        "mask_vectors_for_review": str(vec_out) if vec_out else None,
        "tile_size_px": 768,
        "overlap_px": 96,
        "tile_count": len(tiles),
        "tiles": tiles,
        "extraction_count": len(extractions),
        "extractions": extractions,
    }
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result
