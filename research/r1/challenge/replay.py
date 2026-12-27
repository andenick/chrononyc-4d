"""Replay the fixed blind patch challenge from the private scratch directory."""
import hashlib
import json
from pathlib import Path
import sys

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]).resolve()
RUN = BASE / "r1-run"
QA = RUN / "inspection-qa"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


assert digest(HERE / "key.json") == "3c5351797451451b70f8ec0e930e8d0fd8c0a863f69ee29c46cf9ad48a3ba161"
assert digest(HERE / "observations.json") == "f1631aff98033ed2106cab789b6f74c6797ff48d76433cc30c2d9b1895e18eff"
rows = json.loads((HERE / "key.json").read_text())
frames = json.loads((QA / "frames.json").read_text())
assert len(frames) == 104
for f in frames:
    assert digest(QA / f["frame"]) == f["sha256"]
    assert not f["accepted"] and 0 < f["draws"] < 250
sheets = []
for item in rows:
    slug = item["slug"]
    year = item["epoch"]
    key = item["key"]
    raw = BASE / item["raw_path"]
    assert digest(raw) == item["source_sha256"]
    x0,y0,x1,y1 = item["raw_box_half_open"]
    source = cv2.imread(str(raw))[y0:y1,x0:x1]
    scene = json.loads((RUN/"inspection/review"/slug/"scene.json").read_text())
    w,s,e,n = scene["box"]
    u,v = item["anchor"]
    grid = item["grid"]
    # The desktop frame uses a 1092 by 833 canvas below a 67 px header.
    scale = max((e-w)/1092,(n-s)/833)*1.06
    x = round(546+((u+.5)/grid-.5)*(e-w)/scale)
    y = round(483.5+((v+.5)/grid-.5)*(n-s)/scale)
    r = round(40/scale)
    inputs = [source]
    for suffix in ("","-outline"):
        image = cv2.imread(str(QA / f"1440-{slug}-{year}{suffix}.png"))
        assert image.shape == (900,1440,3)
        inputs.append(image[y-r:y+r,x-r:x+r])
    def tile(img):
        return cv2.resize(img,(270,270),interpolation=cv2.INTER_NEAREST)
    board = np.hstack(list(map(tile,inputs)))
    cv2.putText(board,key,(4,25),0,.8,(30,50,255),2)
    sheets.append(board)
    print(key,slug,year,"frame center",x,y,"half-width",r)
if len(sys.argv)>2:
    target = Path(sys.argv[2]).resolve()
    if not target.is_relative_to(BASE) or target.is_relative_to(HERE.parents[2]):
        raise ValueError("Choose private scratch storage outside the repository")
    target.mkdir(parents=True,exist_ok=True)
    for i in (0,4):
        assert cv2.imwrite(str(target/f"view-{i}.png"),np.vstack(sheets[i:i+4]))

# Compare apparent roof edges with the cyan plan, never as ground control.
for year in (1924,1951):
    prefix = QA / f"1440-charlotte_st-{year}"
    lum = cv2.imread(str(prefix)+".png",0).astype(float)
    b,g,r = cv2.split(cv2.imread(str(prefix)+"-outline.png"))
    for u in (533,539,545,551):
        peak = np.argmax(np.diff(lum[365:396,u-1:u+2].mean(axis=1)))+366
        cyan = np.flatnonzero(g[360:407,u].astype(float)-r[360:407,u]>20)[0]+360
        print("BX",year,u,"apparent rise row",peak,"first cyan row",cyan)
