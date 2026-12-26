"""Check both published pilot copies, or refresh only their bounding boxes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from chrononyc.license_firewall import evaluate_asset_export
from chrononyc.mesh_bounds import mesh_box, union_box


def corrected(path: Path) -> str:
    data = json.loads(path.read_text(encoding="utf-8"))
    root = data["root"]
    meshes = (path.parent / "meshes").resolve()
    for tile in root["children"]:
        metadata = tile["extras"]
        decision = evaluate_asset_export(metadata["license_tier"], ["aliked", "sam2"], metadata["narrative"])
        if not decision.export_allowed_public_tiles or metadata["export_allowed_public_tiles"] is not True:
            raise PermissionError(f"Blocked by license firewall for {metadata['building_uid']}")
        mesh = (path.parent / tile["content"]["uri"]).resolve()
        if mesh.parent != meshes or "transform" in tile:
            raise ValueError(f"Expected local, untransformed mesh in {path}")
        tile["boundingVolume"]["box"] = mesh_box(mesh)
    root["boundingVolume"]["box"] = union_box(tile["boundingVolume"]["box"] for tile in root["children"])
    return json.dumps(data, indent=2) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="Rewrite only the local tileset JSON files")
    args = parser.parse_args()
    base = Path(__file__).resolve().parents[1]
    changes = {}
    for pilot in ("pilot_zone_a_charlotte_st", "pilot_zone_b_eastern_pkwy"):
        release, viewer = [base / folder / pilot / "tileset.json"
                           for folder in ("r2_dist", "viewer/public/tilesets")]
        expected = corrected(release)
        if corrected(viewer) != expected:
            raise ValueError(f"Conflicting release and viewer copies for {pilot}")
        for path in (release, viewer):
            if path.read_text(encoding="utf-8") != expected:
                changes[path] = expected
    print(f"Noncanonical manifests: {len(changes)} of 4")
    if args.fix:
        for path, expected in changes.items():
            path.write_text(expected, encoding="utf-8")
    return int(bool(changes) and not args.fix)


if __name__ == "__main__":
    raise SystemExit(main())
