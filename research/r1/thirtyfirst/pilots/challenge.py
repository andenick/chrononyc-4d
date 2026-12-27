"""R1AE historical entrance controls. Read caches and stdout only."""
from pathlib import Path
import hashlib,sys,json,itertools,csv
import numpy as np
D=Path(__file__).resolve().parent
R=D.parents[1]
ROOT=R.parents[1]
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,bases,pin,read
from r1_aerial import RES
s=Path(sys.argv[1]).resolve()
Q=Path('/workspace/ChronoNYC-R1AD/QA')
assert pin(D/'design.json')=='26e0ee52008c74a5e5c752cb6989da8b1048068514e38dba3bd2f366b64b7ff1'
assert pin(D/'columns.json')=='49f103c9b1394e74b4e6198a9ba452804644cd021c2185154b23c7ba5508807c'
for f,h in read(D/'design.json')['R1AD_QA'].items():
    assert pin(Q/f)==h
for f in ['areas-c','clocks-c']:
    items=read(Q/f/'report.json')['items']
    for k,v in items.items():
        if k.startswith(('eastern_pkwy','charlotte_st')):
            assert pin(Q/f/k)==v['sha256']
            assert (v['state']['selection']=='visible')==(k.startswith('charlotte_st') and k.endswith('-2026.jpg'))
assert pin(s.parent/'r1w-bk/park96-n5.jpg')=='2a46d9ec73cb91bc39e2dae65d12847e35c55de379583a66c4223fe6b65ff968'
glb=ROOT/'viewer/public/tilesets/pilot_zone_b_eastern_pkwy/meshes/bldg_bk_gap_mckim_columns_1901.glb'
assert pin(glb)==read(R/'twentyfifth/pilots/results.json')['BK']['columns']['glb']
centroids=np.array([[g.centroid.x,g.centroid.y] for g in bases(glb).values()])
proj=centroids-centroids[0]
axis=proj[-1]/np.linalg.norm(proj[-1])
pos=proj@axis
err=proj@np.array([-axis[1],axis[0]])
def ratio(v):
    a,b,c,d=map(float,v)
    return ((c-a)*(d-b))/((d-a)*(c-b))
def test(marks,eps):
    r=[ratio(np.array(marks)+offset) for offset in itertools.product([-eps,eps],repeat=4)]
    return dict(centers=marks,perturb=eps,score=ratio(marks),range=[min(r),max(r)])
checks={
'1896_cap':test([544,1271,1834,2615],6),
'1896_pedestal':test([556,1275,1842,2631],12),
# Secondary check after inspecting the Municipal Club image. Offsets from 411px left crop.
'1912_cap':test([693,981,1172,1323],6),
'1912_base':test([690,979,1169,1320],12)}
a=Study(s.parent/'r1x/viewer/pack','BK')
origin=read(R/'twentysixth/pilots/epochs.json')['sites']['BK02']['origin']
marks=((np.array([[53,173],[236,145]])+origin-2**25)*[RES,-RES]-a.web)*a.ratio+a.origin
sep=float(np.linalg.norm(marks[0]-marks[1]))
assert max(abs(err))<.001
model=ratio(pos[1:5])
result=dict(public=False,approval=False,model_enu=centroids.tolist(),along=pos.tolist(),across=err.tolist(),model=model,equal=ratio([0,1,2,3]),photo=checks,
            exploratory_xy=marks.tolist(),exploratory_separation=sep,best_case_max_residual=abs(sep-pos[-1])/2)
print(json.dumps(result,indent=2))
receipts=read(D/'receipts.json')
assert len({r['id']for r in receipts})==len(receipts)
for r in receipts:
    if r.get('sha256') and not r['id'].startswith('journal'):
        assert pin(s/r['id'])==r['sha256']
