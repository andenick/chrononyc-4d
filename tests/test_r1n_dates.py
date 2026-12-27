"""Chronological archive integrity and annual display regression tests."""
from pathlib import Path
import json
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research/r1/fourteenth"


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def test_native_dates():
    s = read("change/sources")
    original = json.loads((ROOT / "research/r1/second/epochs/epochs.json").read_bytes())
    assert s["catalog_sha256"] == original["catalog_sha256"]
    assert not s["accepted"] and not s["public"] and s["zoom"] == 18 and s["size"] == 256
    assert len(s["cases"]) == 8 and len(s["tiles"]) == 392
    used = set()
    for case in s["cases"].values():
        x, y = case["origin"]
        baseline = original["sites"][case["area"]]["layers"]
        assert len(case["frames"]) == 14 and case["frames"].keys() == baseline.keys()
        for ystr, frame in case["frames"].items():
            layer = s["layers"][ystr]
            assert layer["item"] == baseline[ystr]["catalog_id"]
            assert {f"{ystr}_{i}_{j}.tile" for i in range(x//256,(x+255)//256+1)
                    for j in range(y//256,(y+255)//256+1)} == set(frame["tiles"])
            for key in frame["tiles"]:
                used.add(key)
                _, i, j = key.split(".")[0].split("_")
                assert s["tiles"][key]["url"] == f"{layer['url']}/tile/18/{j}/{i}"
    assert used == set(s["tiles"])


def test_visual_revisions():
    ab, bc = read("change/comparison-ab"), read("change/comparison-bc")
    captures = read("change/captures")
    assert not captures["accepted"] and not captures["public"] and not captures["errors"]
    assert captures["app"] == bc["app"] != bc["previous"] == ab["app"]
    assert ab["previous"] == read("change/decision")["initial"]
    assert len(ab["plan"]) == 7 and not bc["plan"] and ab["sheets"] == bc["sheets"]
    assert sum(map(len,ab["changed"].values())) == 16 and not any(bc["changed"].values())
    assert len(captures["files"]) == 180
    panels = [p for c in captures["cases"].values()
              for row in c["images"] + [c["overlay"],c["composite"]] for p in row["panels"]]
    assert len(panels) == 384 and set(panels) == {k for k in captures["files"] if k.endswith(".png")}
    scores = read("change/orange-abc")
    for name in ["1084306-3d-2018.jpg", "3349056-3d-2024.jpg"]:
        first, _, final = scores[name]
        assert final > first


def test_former_and_current():
    cases = read("change/captures")["cases"]
    for bn, case in cases.items():
        assert len(case["dates"]) == 32
        assert case["dates"]["2024"] == read("change/sources")["cases"][bn]["uid"]
        assert case["composite"]["year"] == 2002 and case["composite"]["match"] == 2001
    keys = cases["1084306"]["dates"]
    assert keys["2018"].startswith("ipkp-") and keys["2022"].startswith("5zhs-")
    assert not any(keys[str(y)] for y in range(2019,2022))
    qn = [cases[k]["dates"] for k in ("4542385","4538214")]
    assert all(not q["2012"] and q["2013"] for q in qn)
    assert qn[0]["2013"] != qn[1]["2013"]


def test_independent_oracle():
    subprocess.run([sys.executable,str(HERE/"independent/check.py")],cwd=ROOT,check=True)


def test_actual_viewer_holds():
    # Run the shipped module so a later UI edit cannot pass solely on archived receipts.
    if not (ROOT/"viewer/node_modules/typescript").exists():
        pytest.skip("Viewer dev dependencies unavailable")
    decision = read("change/decision")["new_holds"]
    js = """
      const ts = require('typescript'), fs = require('fs');
      const file = 'src/scene/TimelineHolds.ts';
      const code = ts.transpileModule(fs.readFileSync(file,'utf8'),
        {compilerOptions:{target:ts.ScriptTarget.ES2020,module:ts.ModuleKind.CommonJS}}).outputText;
      const api = {};
      new Function('exports',code)(api);
      let years = {};
      for (const uid of JSON.parse(process.argv[1])) {
        years[uid] = Array.from({length: 103},(_,i)=>1924+i).filter(y=>api.contested(uid,y));
      }
      console.log(JSON.stringify(years));
    """
    actual = json.loads(subprocess.check_output(["node","-e",js,json.dumps(list(decision))],cwd=ROOT/"viewer"))
    assert actual == {uid:list(range(a,b+1)) for uid,(a,b) in decision.items()}
