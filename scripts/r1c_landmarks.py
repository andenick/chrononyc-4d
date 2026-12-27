"""Stage seven optional diagnostic meshes, outside both checkout and release."""
from pathlib import Path
import argparse
import hashlib
import json

from chrononyc.hero_landmarks_lod3 import build_central_library_lod3, build_soldiers_sailors_arch_lod3


def stage(out: Path):
    if out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose an unsynced inspection folder outside the repository")
    out.mkdir(parents=True, exist_ok=False)
    # Common local axes for comparisons, no adjustment to geographic placement.
    for year in (None, 1892, 1898, 1900, 1901):
        build_soldiers_sailors_arch_lod3(out / f"{year or 'arch'}.glb", yaw_rad=0, study_year=year)
    for name in ("library", "portal"):
        build_central_library_lod3(out / f"{name}.glb", yaw_rad=0, portal_study=name == "portal")
    files = {f.stem: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.glb"))}
    (out / "study.json").write_text(json.dumps(dict(files=files, public=False, historical_approval=False), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    stage(parser.parse_args().output)
