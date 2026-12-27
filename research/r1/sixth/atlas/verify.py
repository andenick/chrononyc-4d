"""Review saved counts and independent address arithmetic, without the image vault."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import csv,json,re
root=Path(__file__).resolve().parent

def read(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

for name,h in re.findall(r"'([^']+)':'([0-9a-f]{64})'",(root/'observations.py').read_text()):
    assert sha256((root/name).read_bytes()).hexdigest()==h
marks=read('marks')
assert len(marks)==11 and {r['eligible'] for r in marks}=={'no'}
assert [r['pid'] for r in marks if float(r['to_window_m'])==0]==['KU3594']
assert len(read('stations'))==40
dist=read('distances')
assert len(dist)==len({(r['code'],r['year']) for r in dist})==80
assert len([r for r in dist if r['mid_axis_m']])==25
assert len([r for r in dist if r['grade']=='read'])==9
assert len([r for r in dist if r['stress_m'] and float(r['stress_m'])>0])==5
for r in dist:
    if r['mid_axis_m']:
        assert abs(float(r['mid_axis_m'])+20-float(r['negative_m']))<.001
a=read('windows')
assert len(a)==len({(r['width'],r['cell']) for r in a})==84
assert all(int(r['maximum'])==0 and int(r['pixels'])>0 for r in a)
pixels=read('pixels')
assert len(pixels)==240
assert len({(r['station'],r['cell'][3:7],r['width']) for r in pixels})==164
ref=json.loads((root.parents[1]/'second/tiles/receipts.json').read_text())
tiles={(r['year'],r['x'],r['y']):r['sha256'][:12] for r in ref['tiles']}
for r in pixels:
    area,year,cell=r['cell'].split('-')
    meta=ref['areas'][{'MN':'union_square','QN':'astoria_33_31'}[area]]
    x,y=meta['xyz18_inclusive'][:2]
    tx,ty,u,v=(int(r[k]) for k in ['tile_x','tile_y','u','v'])
    assert ((tx-x)*256+int(r['tile_u']),(ty-y)*256+int(r['tile_v']))==(u,v)
    assert tiles[int(year),tx,ty]==r['digest_prefix']
    assert (r['flagged']=='True')==(area=='MN' and year=='1924' and (482<=v<505 or 891<=v<919))
print('11 mark exclusions, 80 transects, 84 views and 240 pointer checks verified')
