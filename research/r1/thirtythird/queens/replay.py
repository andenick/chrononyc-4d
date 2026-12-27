"""Reproduce diagnostic offsets and district check."""
import hashlib, json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parent
S = Path(sys.argv[1])
D = S / "r1ag-queens"
P = S / "r1ad/c/pack"
Q = S.parent / "ChronoNYC-R1AF/QA"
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
scene = pinned(P / "review" / slug / "scene.json", json.loads((A/"thirtysecond/queens/design.json").read_text())["scene"])
for directory, key, names in (
    ("areas-c", "items", [slug + "-" + i + ".jpg" for i in
                          ("1924-1924", "1924-2026", "1951-2026", "1996-2026", "2024-2026")]),
    ("field-c", "frames", ["320-QN-new-zoom", "1280-QN-new-card"])
):
    report = pinned(Q / directory / "report.json", design[directory])[key]
    for name in names:
        check((Q / directory / name).with_suffix(".jpg"), report[name]["sha256"])

points = pinned(A / "eleventh/atlas/points.json",
                "3e8b8931e40993c4a1edc199e5dd7d82f4f0f816dea33662955767475840e5ea")
readings = {p["id"]: p["pixels"] for p in points if p["slug"] == slug}
assert "QN00" not in readings
readings["QN00"] = json.loads((A / "thirtysecond/queens/center.json").read_text())["pixels"]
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
        import numpy as np
        def vector(i):
            return [1,base[i].real/100,base[i].imag/100]
        matrix = np.array([vector(i) for i in train])
        coef,_,rank,sig = np.linalg.lstsq(matrix, [delta[i] for i in train], rcond=None)
        pred = np.dot(vector(k),coef)
        w = {i:abs(base[i]-base[k])**-2 for i in train}
        idw = sum(w[i]*delta[i] for i in train)/sum(w.values())
        metrics = [sig[0]/sig[-1],abs(delta[k]),abs(delta[k]-mean([delta[i] for i in train])),
                   abs(delta[k]-idw),abs(delta[k]-pred)]
        rows.append([year,k,'held' if k in hold else 'loo',len(train),int(rank),*[round(float(m),4) for m in metrics]])
    out.extend(rows)
    errors = np.array([q[-4:] for q in rows if q[2]=='loo'])
    print(year,'RMS',np.sqrt((errors**2).mean(axis=0)),'maximum',errors.max(axis=0))
    print([q for q in rows if q[2]=='held' or q[5]>10])

import csv, io
def save(name,header,data):
    stream = io.StringIO()
    w = csv.writer(stream,lineterminator='\n')
    w.writerow(header.split(','))
    w.writerows(data)
    if '--write' in sys.argv:
        (R/name).write_text(stream.getvalue())
    assert (R/name).read_text() == stream.getvalue(), name

save('errors.csv','year,point,test,n,rank,condition,raw_m,mean_m,idw_m,affine_m',out)
from pyproj import Transformer
project = Transformer.from_crs(4326,32618,always_xy=True)
earlier = json.loads((A/'thirtyfirst/queens/receipts.json').read_text())
ranges=[]
for key in ['blocks','lot']:
    for row in pinned(S/'r1ae-queens'/key, earlier[key]['sha256']):
        if row['block'] not in ('623','616','625'):continue
        if key=='lot' and (row['block']!='623' or row['lot'] not in ('37','38','39')):continue
        pts=[local(complex(*project.transform(*point))-complex(590995.4340671609,4513072.0604793755))
             for poly in row['the_geom']['coordinates'] for point in poly[0]]
        x,y=[p.real for p in pts],[p.imag for p in pts]
        ranges.append([row['block'],row.get('lot',''),*[round(i,3) for i in [min(x),max(x),min(y),max(y)]]])
        if key=='blocks' and row['block']=='623':
            v=[max(pts,key=lambda a:d.real*a.real+d.imag*a.imag) for d in (-1+1j,1+1j,1-1j,-1-1j)]
            edges=np.array([abs(v[i]-v[(i+1)%4])/.3048 for i in range(4)])
            print('NESW feet',edges,'less CP417',edges-[194.66,928.28,194.97,928.34])
print(ranges)
save('modern.csv','block,lot,minX,maxX,minY,maxY',ranges)

from collections import Counter
permits=Counter((i['propertylot'],i['permitnumber'],i['issuancedate'][:10]) for i in
                json.loads((D/'hphy-6g7m').read_text()) if i['propertyborough']=='Queens')
print(permits)
records=json.loads((R/'receipts.json').read_text())
review=[]
trace=[]
def add(topic,key,locator,text,limit,follow):
    idx='QN/'+topic
    item=records[key]
    assert item['status']==200 and item['sha256']
    review.append([idx,text,'R1AG_QUEENS.md',limit,follow,'open'])
    trace.append([idx,text,item['url'],locator,item['sha256']])

add('E06/T02','pic1918_17','1918 p17 completed assessment contracts between 80th St and Fairview Ave',
    'The 1918 completed grading table lists the east side of Fourth between Broadway and Jamaica as RG&F in Ward 1',
    'No measured rise or original natural grade','Locate the street profile for Fourth')
add('E06/T03','pic1920_20','1920 p20 lower table fourth row LP 1257 map 696',
    'The 1920 assessment index links Fourth Avenue Broadway to Jamaica with LP 1257 and map 696',
    'No tax lot or plan geometry in this list','Find the assessed parcel schedule and original map')
add('E06/T03','pic1918_45','1918 p45 House Numbers first paragraph',
    'The house number map underway concerns the old Village of Jamaica',
    'Jamaica Avenue in Astoria is a different locator','Require a First Ward numbering map')
add('E06/T06','pic1918_21','1918 p21 final Fourth Avenue row C&F',
    'The Fourth Avenue assessment list indicates C&F between Broadway and Jamaica',
    'No side or individual entrance is specified here','Locate the flagging detail and entrance grade')
add('E06/T07','pic1917_30','1917 p30 penultimate bid',
    'The 1917 east side Fourth Avenue bid between Broadway and Jamaica lists RGC&F at 1862.75 dollars',
    'Bid scope differs from the later completion code','Resolve any revisions against the final account')
add('E06/T07','pic1920_19','1920 p19 paving completed row 3 under Sheet Asph.',
    'The 1920 paving completion list records sheet asphalt on Fourth Avenue from Broadway to Jamaica at 22149.95 dollars',
    'The limits do not specify the junction treatment','Check map 696 for endpoint details')
add('E06/T08','pic1920_20','1920 p20 railroad area table Main Street',
    'The Main Street railroad area entry with the same endpoints falls in Ward 3',
    'Cannot place these tracks on First Ward Fourth Avenue','Require a local rail permit')
add('E06/T09','pic1918_45','1918 p45 Subsurface Standardization last paragraph',
    'The borough reports mapping of underground conditions had so far progressed only in Long Island City',
    'No utility alignment on Fourth is documented here','Find the surviving First Ward substructure sheet')
add('E06/T11','pic1917_70','1917 p70 Extension of Service First Ward Fifth Avenue',
    'Street cleaning expanded to paved Fifth Avenue between Broadway and Jamaica in 1917',
    'Adjacent street rather than Fourth','Check subsequent extensions on Fourth')
add('E06/T12','pic1917_71','1917 p71 Schedule for Snow Removal Ward 1',
    'The snow schedule separates railway companies from Bureau street cleaning in the First Ward',
    'No specific street or snowfall date','Check route schedule and event records')
add('E10/T09','hphy-6g7m','Queens 00623 0037 Q-Relay-0066835',
    'The 2025 September 12 approved water relay record belongs to lot 37 on Queens block 623',
    'Separate parcel from lots 38 and 39','Check original permit drawing before locating service')
save('review.csv','id,observation,report,limit,next_check,status',review)
save('trace.csv','id,observation,url,locator,sha256',trace)
