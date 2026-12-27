"""
P2 COLMAP 4.2.1+ (ALIKED/DISK) + standalone gsplat >= 1.5.3 + offline gotiler -> Spark.js .spz.

Enforces Green-tier commercial-clean CV/3DGS rules:
- Feature extractors: ONLY ALIKED (BSD-3) or DISK (Apache-2.0) — blocks SuperPoint & NC models
- Mapper: COLMAP >= 4.2.1 integrated 'colmap_global' — rejects archived standalone glomap
- Trainer: standalone gsplat >= 1.5.3 (sm_120) — rejects nerfstudio 1.1.5 / gsplat 1.4.0 & INRIA 3DGS
- Tiler: mfbonfigli/gotiler (AGPL-3.0) offline local CLI ONLY — rejects public SaaS wrapping
- Output .spz budget: <= 10 MB per file for Cloudflare R2/Pages constraints
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any

from chrononyc.license_firewall import evaluate_asset_export

ALLOWED_FEATURE_EXTRACTORS: frozenset[str] = frozenset({"aliked", "disk"})
ALLOWED_SPLAT_BACKENDS: frozenset[str] = frozenset({"gsplat"})
SPZ_MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB ceiling per single asset

DISALLOWED_LEGACY_COMPONENTS: dict[str, str] = {
    "glomap": "Standalone colmap/glomap was archived March 2026; use COLMAP >= 4.2.1 integrated colmap_global.",
    "nerfstudio==1.1.5": "nerfstudio 1.1.5 pins pre-Blackwell gsplat==1.4.0; use standalone gsplat >= 1.5.3.",
    "gsplat==1.4.0": "gsplat 1.4.0 predates Blackwell sm_120; require gsplat >= 1.5.3.",
}


def _parse_version_tuple(raw: str | tuple[int, ...]) -> tuple[int, int, int]:
    if isinstance(raw, tuple):
        return (raw[0], raw[1] if len(raw) > 1 else 0, raw[2] if len(raw) > 2 else 0)
    parts = [int(p) for p in str(raw).strip().lstrip("v").split(".")[:3] if p.isdigit()]
    while len(parts) < 3:
        parts.append(0)
    return (parts[0], parts[1], parts[2])


def validate_splat_pipeline_config(cfg: dict[str, Any]) -> dict[str, Any]:
    """Strictly validate COLMAP/ALIKED-DISK/gsplat/gotiler pipeline configuration against ADR firewall."""
    extractor = str(cfg.get("feature_extractor", "")).strip().lower()
    if extractor not in ALLOWED_FEATURE_EXTRACTORS:
        raise ValueError(
            f"Blocked feature_extractor '{extractor}': only {sorted(ALLOWED_FEATURE_EXTRACTORS)} are permitted "
            "(SuperPoint, PerspectiveFields, EfficientLoFTR, DUSt3R/MASt3R/VGGT are forbidden)."
        )

    mapper = str(cfg.get("mapper", "")).strip().lower()
    if mapper != "colmap_global":
        raise ValueError(
            f"Unsupported mapper '{mapper}': require 'colmap_global' (COLMAP >= 4.2.1 integrated global mapper; "
            "standalone archived glomap is rejected)."
        )
    colmap_ver = _parse_version_tuple(cfg.get("colmap_version", "4.2.1"))
    if colmap_ver < (4, 2, 1):
        raise ValueError(f"COLMAP version {colmap_ver} < required (4, 2, 1) for integrated global mapper.")

    trainer = str(cfg.get("splat_trainer", "")).strip().lower()
    if trainer not in ALLOWED_SPLAT_BACKENDS:
        raise ValueError(
            f"Blocked splat_trainer '{trainer}': only standalone 'gsplat' (>=1.5.3, Apache-2.0) is permitted."
        )
    gsplat_ver = _parse_version_tuple(cfg.get("gsplat_min_version", "1.5.3"))
    if gsplat_ver < (1, 5, 3):
        raise ValueError(
            f"gsplat version {gsplat_ver} < (1, 5, 3); pre-Blackwell gsplat 1.4.0 / nerfstudio 1.1.5 rejected."
        )

    gotiler_mode = str(cfg.get("gotiler_mode", "offline_local_cli")).strip().lower()
    if gotiler_mode != "offline_local_cli":
        raise PermissionError(
            f"AGPL-3.0 guardrail: gotiler_mode='{gotiler_mode}' rejected; "
            "mfbonfigli/gotiler is strictly limited to 'offline_local_cli' execution on hamtaro."
        )

    ml_components = [str(c) for c in cfg.get("ml_components_used", [])]
    ml_components.extend([extractor, trainer, "colmap_global"])
    for c in ml_components:
        key = c.strip().lower()
        if key in DISALLOWED_LEGACY_COMPONENTS:
            raise ValueError(DISALLOWED_LEGACY_COMPONENTS[key])

    source_tier = str(cfg.get("source_license_tier", "")).strip().lower()
    decision = evaluate_asset_export(source_tier, ml_components, str(cfg.get("narrative_text", "")))
    if not decision.export_allowed_public_tiles:
        raise PermissionError(f"Splat pipeline rejected by license firewall: {decision.reason}")

    return {
        "valid": True,
        "pilot_slug": cfg.get("pilot_slug", "charlotte_st"),
        "hero_block": cfg.get("hero_block", ""),
        "feature_extractor": extractor,
        "mapper": mapper,
        "colmap_version": ".".join(map(str, colmap_ver)),
        "splat_trainer": trainer,
        "gsplat_min_version": ".".join(map(str, gsplat_ver)),
        "gotiler_mode": gotiler_mode,
        "source_license_tier": source_tier,
        "firewall_reason": decision.reason,
        "cuda_arch_target": "sm_120",
    }


def validate_spz_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    """Verify a compiled .spz hero-block manifest meets ENU anchor and <=10 MB R2 limits."""
    required = ("pilot_slug", "hero_block", "spz_file", "spz_bytes", "enu_offset_xyz", "license_tier", "ml_components_used")
    missing = [k for k in required if k not in manifest]
    if missing:
        raise ValueError(f"SPZ manifest missing required fields: {missing}")

    size_b = int(manifest["spz_bytes"])
    if size_b <= 0 or size_b > SPZ_MAX_FILE_BYTES:
        raise ValueError(f"SPZ file size {size_b} bytes outside (0, {SPZ_MAX_FILE_BYTES}] R2 single-file budget.")

    enu = manifest["enu_offset_xyz"]
    if not (isinstance(enu, list) and len(enu) == 3 and all(type(v) in (int, float) and math.isfinite(v) for v in enu)):
        raise ValueError(f"enu_offset_xyz must be a 3-number list, got {enu!r}")

    components = manifest["ml_components_used"]
    if not isinstance(components, list) or not all(isinstance(c, str) for c in components):
        raise ValueError("ml_components_used must be a list of component names")
    decision = evaluate_asset_export(str(manifest["license_tier"]), components)
    if not decision.export_allowed_public_tiles:
        raise PermissionError(f"SPZ manifest blocked by license firewall: {decision.reason}")

    names = {component.lower().strip() for component in components}
    if not names.intersection(ALLOWED_FEATURE_EXTRACTORS) or "gsplat" not in names:
        raise ValueError("Require ALIKED or DISK and standalone gsplat provenance")
    if manifest.get("feature_extractor") and manifest["feature_extractor"] not in ALLOWED_FEATURE_EXTRACTORS:
        raise ValueError("Invalid feature extractor")
    if manifest.get("gotiler_mode", "offline_local_cli") != "offline_local_cli":
        raise PermissionError("Only offline gotiler is permitted")
    return {"valid": True, "spz_bytes": size_b, "spz_mb": round(size_b / (1024 * 1024), 3), "export_allowed": True}


def build_splat_execution_dag(cfg: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Generate validated COLMAP 4.2.1+ -> standalone gsplat >=1.5.3 -> offline gotiler -> .spz DAG."""
    validated = validate_splat_pipeline_config(cfg)
    odir = Path(out_dir).resolve()
    images_dir = Path(cfg.get("images_dir", odir / "images"))
    db_path = odir / "colmap.db"
    sparse_dir = odir / "sparse"
    ply_path = odir / f"{validated['pilot_slug']}_{validated['hero_block'] or 'hero'}.ply"
    spz_tiles_dir = odir / "spz_tiles"
    spz_name = f"{validated['pilot_slug']}_{validated['hero_block'] or 'hero'}.spz"
    enu_offset = list(cfg.get("enu_offset_xyz", [0.0, 0.0, 0.0]))

    commands = [
        {
            "stage": "hloc_extract_match",
            "tool": f"hloc+{validated['feature_extractor']}+lightglue",
            "cmd": [
                "python3", "-m", "hloc.extract_features",
                "--extractor", validated["feature_extractor"],
                "--image_dir", str(images_dir),
                "--export_dir", str(odir / "hloc"),
            ],
        },
        {
            "stage": "colmap_global_mapper",
            "tool": f"colmap>={validated['colmap_version']}",
            "cmd": [
                "colmap", "global_mapper",
                "--database_path", str(db_path),
                "--image_path", str(images_dir),
                "--output_path", str(sparse_dir),
            ],
        },
        {
            "stage": "gsplat_train_sm120",
            "env": {"TORCH_CUDA_ARCH_LIST": "12.0"},
            "tool": f"gsplat>={validated['gsplat_min_version']}",
            "cmd": [
                "python3", "-m", "gsplat.examples.simple_trainer", "default",
                "--data_dir", str(odir),
                "--result_dir", str(odir / "gsplat_out"),
            ],
        },
        {
            "stage": "gotiler_offline_spz",
            "license_note": "AGPL-3.0 offline local CLI only — never wrap as SaaS",
            "tool": "mfbonfigli/gotiler",
            "cmd": [
                "gotiler",
                "--input", str(ply_path),
                "--output", str(spz_tiles_dir),
                "--extension", "KHR_gaussian_splatting",
                "--compression", "spz",
            ],
        },
    ]

    manifest_template = {
        "schema_version": "1.0.0",
        "pilot_slug": validated["pilot_slug"],
        "hero_block": validated["hero_block"] or "hero",
        "spz_file": spz_name,
        "spz_bytes": 0,  # populated after gotiler writes artifact
        "max_allowed_bytes": SPZ_MAX_FILE_BYTES,
        "enu_offset_xyz": enu_offset,
        "feature_extractor": validated["feature_extractor"],
        "mapper": validated["mapper"],
        "splat_trainer": validated["splat_trainer"],
        "gotiler_mode": validated["gotiler_mode"],
        "license_tier": validated["source_license_tier"],
        "ml_components_used": [validated["feature_extractor"], validated["splat_trainer"], "colmap_global"],
        "export_allowed_public_tiles": True,
        "viewer_url_example": f"?splat=./splats/{spz_name}&splat_enu={','.join(str(v) for v in enu_offset)}",
    }

    return {
        "validated_config": validated,
        "out_dir": str(odir),
        "tools_present": {
            "colmap": shutil.which("colmap") is not None,
            "gotiler": shutil.which("gotiler") is not None,
        },
        "commands": commands,
        "spz_manifest_template": manifest_template,
    }


def execute_splat_dag(dag: dict[str, Any]) -> dict[str, Any]:
    """Execute a validated splat DAG on hamtaro WSL2 (requires colmap, CUDA sm_120 gsplat, gotiler)."""
    if not dag["tools_present"]["colmap"] or not dag["tools_present"]["gotiler"]:
        raise RuntimeError("Missing required GPU/tiling binaries (colmap, gotiler); run on hamtaro RTX 5090 WSL2.")
    odir = Path(dag["out_dir"])
    odir.mkdir(parents=True, exist_ok=True)
    import os

    output = odir / "spz_tiles"
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Use a fresh splat output directory to avoid stale artifacts")
    for step in dag["commands"]:
        env = os.environ.copy()
        env.update(step.get("env", {}))
        subprocess.run(step["cmd"], cwd=str(odir), env=env, check=True)

    artifacts = sorted(output.rglob("*.spz"))
    if len(artifacts) != 1 or not artifacts[0].is_file() or not artifacts[0].resolve().is_relative_to(odir):
        raise RuntimeError("Expected one local hero .spz file before recording completion")
    artifact = artifacts[0]
    manifest = {**dag["spz_manifest_template"], "spz_file": artifact.relative_to(odir).as_posix(),
                "spz_bytes": artifact.stat().st_size}
    manifest["viewer_url_example"] = manifest["viewer_url_example"].replace(
        dag["spz_manifest_template"]["spz_file"], artifact.name)
    validate_spz_manifest(manifest)
    manifest_path = odir / "spz_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {"status": "completed", "manifest_path": str(manifest_path)}
