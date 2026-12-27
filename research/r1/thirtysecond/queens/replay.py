"""Reproduce diagnostic offsets and district check."""
import hashlib, json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parent
S = Path(sys.argv[1])
D = S / "r1af-queens"
P = S / "r1ad/c/pack"
Q = S.parent / "ChronoNYC-R1AE/QA"
A = R.parents[1]
slug = "astoria_33_31"
design = json.loads((R / "design.json").read_text())


def check(file, digest):
    assert hashlib.sha256(file.read_bytes()).hexdigest() == digest, file
    return file


def pinned(file, digest):
    return json.loads(check(file, digest).read_text())


for file, record in json.loads((R / "receipts.json").read_text()).items():
    if record["sha256"]:
        check(D / file, record["sha256"])
check(S / "r1d-mn/cp417.pdf", "f2df92366ddc25f5910a2a6b070c44a29177da98b68f767f9b7531ea084c3c0e")
scene = pinned(P / "review" / slug / "scene.json", design["scene"])
for directory, key, names in (
    ("areas-c", "items", [slug + "-" + i + ".jpg" for i in
                          ("1924-1924", "1924-2026", "1951-2026", "1996-2026", "2024-2026")]),
    ("field-d", "frames", ["320-QN-zoom", "320-QN-records"])
):
    report = pinned(Q / directory / "report.json", design[directory])[key]
    for name in names:
        check((Q / directory / name).with_suffix(".jpg"), report[name]["sha256"])

points = pinned(A / "eleventh/atlas/points.json",
                "3e8b8931e40993c4a1edc199e5dd7d82f4f0f816dea33662955767475840e5ea")
readings = {p["id"]: p["pixels"] for p in points if p["slug"] == slug}
assert "QN00" not in readings
readings["QN00"] = json.loads((R / "center.json").read_text())["pixels"]
hold = {"QN00", "QN10"}
l, b, r, t = scene["box"]
for year in ["1924", "1951", "1996", "2024"]:
    img = scene["images"][year]
    check(P / img["path"], img["sha256"])
    assert img["size"] == [1323, 1331]


def xy(pt):
    return complex(l + (r-l)*pt[0]/1323, t + (b-t)*pt[1]/1331)


def mean(values):
    return sum(values) / len(values)


def local(p):
    return p * complex(.857, .515) / abs(complex(.857, .515))


base = {k: xy(v["2024"]) for k, v in readings.items()}
out = []
for year in ["1924", "1951", "1996"]:
    delta = {k: xy(v[year]) - base[k] for k, v in readings.items() if v[year]}
    pool = sorted(set(delta) - hold)
    rows = []
    for k in sorted(delta):
        train = [i for i in pool if k != i]
        mu = mean([delta[i] for i in train])
        w = {i: abs(base[k]-base[i])**-2 for i in train}
        pred = sum(w[i]*delta[i] for i in train) / sum(w.values())
        d = delta[k]
        errors = [abs(d), abs(d-mu), abs(d-pred), abs(d+pred)]
        if k in pool:
            rows.append(errors)
        out.append([year, k, "held" if k in hold else "leave-one-out", len(train)] +
                   [round(v, 3) for v in (d.real, d.imag, local(d).real, -local(d).imag,
                                          mu.real, mu.imag, pred.real, pred.imag, *errors)])
    print(year, "training LOO RMSE m", [round(math.sqrt(mean([x*x for x in col])), 3)
                                        for col in zip(*rows)])
header = "year,id,role,n,east,north,toward34,towardBroadway,meanE,meanN,idwE,idwN,raw_m,mean_m,idw_m,reverse_m"
results = "\n".join([header] + [",".join(map(str, row)) for row in out]) + "\n"
if "--write" in sys.argv:
    (R/"checks.csv").write_text(results)
assert (R/"checks.csv").read_text() == results

print("cross-span departure ft", 2*(97+7/12)-195.24, 2*97.7-195.24)
south, north = [(40+670+8/12+d)*.3048 for d in (0,175)]
print("approximate longitudinal reach m", south, north)
for rec in scene["records"]:
    if rec.get("kind") != "building":
        continue
    middle = local(mean([complex(*pt) for pt in rec["parts"][0][0]]))
    if -(35+195.24)*.3048 < middle.real < -35*.3048 and south < middle.imag < north:
        print(rec["bin"], rec.get("bbl"), rec.get("address"), round(middle.real), round(middle.imag))

# Perturb only the historical centre. Keep its 2024 anchor and trained shifts fixed.
for row in out:
    if row[1] == "QN00":
        d, mu, iw = (complex(*row[s:s+2]) for s in (4, 8, 10))
        for name, est in [("mean", mu), ("local", iw)]:
            radius = (abs(d)**2 - abs(d-est)**2)/(2*abs(est))
            print(row[0], name, "signed m to tie original distance", round(radius, 3))
