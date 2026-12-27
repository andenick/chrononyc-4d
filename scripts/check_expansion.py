"""Check the expansion milestones by executing their assertions, with monotone promotion."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import os

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "tools/rails/kaizen_ratchet.json"
CHECKS = ("survey", "catalog", "asset_data", "storage_contract", "offline_atlas", "release_denied")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wave", type=int, choices=range(7), default=6)
    p.add_argument("--promote", action="store_true")
    args = p.parse_args()
    config = json.loads(CONFIG.read_text())
    if set(config["metrics"]) != set(CHECKS):
        raise ValueError("Unexpected rail configuration")
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    tests = []
    for i, key in enumerate(CHECKS, 1):
        row = config["metrics"][key]
        if row["floor"] not in (0, 1) or row["target"] != 1 or row["epsilon"] != 0:
            raise ValueError(key)
        if i <= args.wave or row["floor"] == 1:
            tests.append("tests/test_expansion.py::test_"+key)
            if args.promote:
                row["floor"] = 1
    wave = max(config["wave"], args.wave)
    if wave >= 3:
        tests += ["tests/test_expansion_archives.py", "tests/test_expansion.py::test_snapshot_identity_and_anchors",
                  "tests/test_expansion.py::test_aerial_checks"]
    if wave >= 4:
        tests += ["tests/test_expansion_storage.py", "tests/test_expansion_load.py"]
    if wave >= 6:
        tests.append("tests/test_expansion_isolation.py")
    if tests:
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "check.xml"
            subprocess.run([sys.executable, "-m", "pytest", "-q", "--junitxml", str(report), *tests],
                           cwd=ROOT, env=env, check=True)
            if ET.parse(report).find(".//skipped") is not None:
                raise SystemExit("A skipped test cannot certify a wave. Check local PostGIS.")
    if wave >= 5:
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, "scripts/build_expansion_review.py", folder], cwd=ROOT, env=env, check=True)
            subprocess.run([sys.executable, "web/expansion/qa_atlas.py", str(Path(folder)/"ChronoNYC-Field-Atlas.html")],
                           cwd=ROOT, env=env, check=True)
    if args.promote:
        config["wave"] = max(config["wave"], args.wave)
        CONFIG.write_text(json.dumps(config, indent=2)+"\n")


if __name__ == "__main__":
    main()
