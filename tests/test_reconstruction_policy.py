"""Automated tests for ChronoNYC 4D Reconstruction Policy v2.0 (SQL 003, multi-material GLB, zero-window guard)."""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import psycopg
import pytest

from chrononyc.hero_landmarks_lod3 import (
    build_bailey_fountain_lod3,
    build_central_library_lod3,
    build_mckim_columns_pavilions_lod3,
    build_mt_prospect_reservoir_lod3,
    build_soldiers_sailors_arch_lod3,
)
from chrononyc.reconstruction_policy import assert_policy_invariants

REPO_ROOT = Path(__file__).resolve().parent.parent
PG_DSN = os.environ.get(
    "CHRONONYC_PG_DSN",
    "postgresql://chrononyc:change_me_local_only@127.0.0.1:5439/chrononyc_4d",
)


def _inspect_glb(path: Path) -> tuple[list[str], float]:
    raw = path.read_bytes()
    assert raw[:4] == b"glTF"
    jlen = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20 + jlen].decode("utf-8"))
    blob = raw[20 + jlen + 8:]
    mats = [m["name"] for m in gltf["materials"]]
    max_a = 0.0
    for prim in gltf["meshes"][0]["primitives"]:
        acc = gltf["accessors"][prim["attributes"]["COLOR_1"]]
        assert acc["type"] == "VEC4"
        bv = gltf["bufferViews"][acc["bufferView"]]
        arr = np.frombuffer(blob, dtype=np.float32, count=acc["count"] * 4, offset=bv.get("byteOffset", 0)).reshape(acc["count"], 4)
        max_a = max(max_a, float(arr[:, 3].max()))
    return mats, max_a


def test_python_policy_rejects_windows_on_monuments_and_ruins():
    for cat in ("monument_arch", "monument_fountain", "monument_colonnade", "infrastructure_reservoir", "ruin_shell_fire_damaged"):
        with pytest.raises(ValueError):
            assert_policy_invariants({"building_uid": "x", "structure_category": cat, "allow_shader_windows": True, "fenestration_style": 0})
        with pytest.raises(ValueError):
            assert_policy_invariants({"building_uid": "x", "structure_category": cat, "allow_shader_windows": False, "fenestration_style": 1})


def test_multi_material_lod3_monuments_have_strictly_zero_windows(tmp_path: Path):
    for fn, name, expected_min_mats in [
        (build_soldiers_sailors_arch_lod3, "arch.glb", 4),
        (build_bailey_fountain_lod3, "fountain.glb", 3),
        (build_mckim_columns_pavilions_lod3, "mckim.glb", 3),
        (build_mt_prospect_reservoir_lod3, "res.glb", 4),
    ]:
        p = fn(tmp_path / name)
        mats, max_a = _inspect_glb(p)
        assert len(mats) >= expected_min_mats, f"{name} expected >={expected_min_mats} mats, got {mats}"
        assert max_a == 0.0, f"{name} leaked window COLOR_1.a={max_a}"

    # Central Library has limestone + granite + gilded bronze + dark wing slots (style 6 = 0.6)
    lib_p = build_central_library_lod3(tmp_path / "lib.glb")
    mats, max_a = _inspect_glb(lib_p)
    assert "mat_gilded_carved_portal_bronze" in mats
    assert "mat_indiana_oolitic_limestone_buff" in mats
    assert abs(max_a - 0.6) < 1e-4


def test_postgis_003_chk_monument_zero_windows_rejects_violations():
    with psycopg.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            with pytest.raises(psycopg.errors.CheckViolation):
                cur.execute(
                    """
                    INSERT INTO citydb.chrononyc_reconstruction_dossier (
                        building_uid, pilot_slug, structure_category, allow_shader_windows, fenestration_style,
                        primary_material_id, base_material_id, accent_material_id, roof_material_id
                    ) VALUES (
                        'bldg_bk_gap_arch_1892', 'eastern_pkwy', 'monument_arch', TRUE, 1,
                        'mat_indiana_oolitic_limestone_buff', 'mat_belgian_block_granite_paver',
                        'mat_oxidized_statuary_bronze_verdigris', 'mat_indiana_oolitic_limestone_buff'
                    )
                    """
                )
            conn.rollback()


def test_validate_reconstruction_policy_cli_strict():
    res = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate_reconstruction_policy.py"), "--strict"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"Policy validator failed:\n{res.stdout}\n{res.stderr}"
