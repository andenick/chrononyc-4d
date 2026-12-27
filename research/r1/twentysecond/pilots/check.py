"""R1V. Verify evidence locally, test current axes as geographic disambiguators only."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from shapely import LineString,union_all
from pyproj import Transformer

here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
read=lambda p: json.loads(p.read_bytes())
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
src=scratch/'r1v-pilots'
assert digest(here/'freeze.json')=='0c83d5f3109e6384f8e1267a7e7284dabba27580dafb4a6c17e112e1e305a328'
axes_path=here.parents[1]/'sixth/pilots/axes.json'
axes=read(axes_path)
out={'axes':digest(axes_path)}
for k,slug,pairs in [
    ('BX','charlotte_st',[('BOSTON RD','CHARLOTTE ST'),('BOSTON RD','SUBURBAN PL'),('CROTONA PARK E','CHARLOTTE ST')]),
    ('BK','eastern_pkwy',[('FLATBUSH AVE','VANDERBILT AVE'),('FLATBUSH AVE','EASTERN PKWY'),('EASTERN PKWY','WASHINGTON AVE')])]:
    f=scratch/'r1u/viewer/pack/review'/slug
    scene=read(f/'scene.json')
    assert scene['registration_accepted'] is False
    x0,y0,x1,y1=scene['box']
    a,b,c,d=scene['extent']
    tr=Transformer.from_crs(4326,scene['crs'],always_xy=True).transform
    def road(name):
        def local(coords):
            return (np.array(tr(*np.asarray(coords).T)).T-[a,b])/[c-a,d-b]*[x1-x0,y1-y0]+[x0,y0]
        result=union_all([LineString(local(coords)) for r in axes[k+'CS'] if r['full_street_name']==name
                          for coords in r['the_geom']['coordinates']])
        assert not result.is_empty,name
        return result
    obj=out[k]={'scene':digest(f/'scene.json')}
    for year in ['1924','1947','1951','2024']:
        path=f/(year+('.png' if year=='1947' else '.webp'))
        with Image.open(path) as im:
            obj[year]=[digest(path),im.size]
        assert digest(path)==scene['images'][year]['sha256']
    w,h=obj['1924'][1]
    for one,two in pairs:
        u,v=road(one),road(two)
        hit=u.intersection(v)
        obj[one+' / '+two]={'axis_gap_m':round(u.distance(v),2),'px1924':None if hit.is_empty else [
            round((hit.centroid.x-x0)*w/(x1-x0)),round((y1-hit.centroid.y)*h/(y1-y0))]}
# Descriptive after inspection. A modern road chord does not imply a rail centerline.
for year in ['1924','1951','2024']:
    p=scratch/'r1u/viewer/pack/review/charlotte_st'/(year+'.webp')
    vals=np.asarray(Image.open(p).convert('L'))
    scores=[]
    for x in [675,720,765,810]:
        y=round(673-(x-626)*23/253)
        profile=vals[y-16:y+17,x-5:x+6].mean(axis=1)
        scores.append([int(np.argmin(profile))-16,round(float(np.ptp(profile)),1)])
    out['BX']['min_offset_range_'+year]=scores
for r in read(here/'receipts.json'):
    assert r['public'] is False
    if r['sha256']:
        # Direct PDFs were processed in memory, only the extractions are pinned locally.
        assert digest(src/r['key'])==r.get('text_sha256',r['sha256'])
    if 'ocr_sha256' in r:
        assert digest(src/(r['key']+'-ocr'))==r['ocr_sha256']
def norm(name):
    return ' '.join((src/name).read_text().lower().split())
assert 'august 23, 1920. two tracks are being operated' in norm('irt_djvu.txt')
assert 'of the fourteen stations' in norm('e08-28_djvu.txt')
assert 'morris park ave.' in norm('red_djvu.txt')
assert read(src/'red-meta')['metadata']['date']=='1922'  # Conflict with photographed title.
assert 'cf-turnstile' in norm('eraview')
decoded=json.loads(json.dumps(out))
if (here/'result.json').exists():
    assert decoded==read(here/'result.json')

assert '177th st, boston rd, 180th' in norm('red_djvu.txt')
assert 'brooklyn' in norm('e08-28_djvu.txt') and 'aug. 238' in norm('e08-28_djvu.txt')
assert 'prospect park line in moline' in norm('e10-16_djvu.txt')
assert 'tri-state trolley abandonments' in norm('1967idx-ocr')
assert '12-71:9' in norm('1971idx-ocr')
assert sum(abs(x)==16 for x,_ in out['BX']['min_offset_range_1951'])==3
assert all(abs(x)<16 for x,_ in out['BX']['min_offset_range_2024'])
assert all(out['BK'][k]['px1924'] is None for k in out['BK'] if k.startswith('FLATBUSH'))
rows=list(csv.DictReader((here/'review.csv').open()))
ids={r['id'] for r in csv.DictReader((scratch.parent/'ChronoNYC-Program/coverage.csv').open())}
assert len(rows)==len({r['id'] for r in rows})==8
assert all(r['id'] in ids and r['status']=='open' and r['report']=='R1V_PILOTS.md' for r in rows)
print(json.dumps(out,indent=2))
