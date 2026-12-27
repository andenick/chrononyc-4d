"""Offline receipts and independent decoded-ID checks on original R1S A and B."""
from pathlib import Path
from hashlib import sha256
import json
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import Point,Polygon

ROOT = Path(__file__).resolve().parent
BINS = {'bankfront':'1017788','bankcorner':'1017788','north31':'4009053','south31':'4008898'}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def run(s):
    for r in read(ROOT/'sources.json'):
        if r.get('sha256'):
            assert digest(s/r.get('cache','r1s-atlas')/r['key'])==r['sha256']
    cache = s/'r1s-atlas'
    roads = read(cache/'DCM')
    assert not any(r.get('old_st_nm') for r in roads)
    assert {'33 Street','31 Avenue'}<={r['street_nm']for r in roads}
    assert all(not read(cache/key) for key in ('DCML','DCMA','DCMP'))
    out = dict(accepted=False,design=digest(ROOT/'design.json'),sources=digest(ROOT/'sources.json'),
               street_count=len(roads),streets=sorted({r['street_nm'] for r in roads}),runs={})
    city=read(cache/'N35')
    assert len(city)==1 and city[0]['addresspointid']=='12604'
    assert not read(cache/'ALL35')
    scene=s/'r1r/b/pack/review/astoria_33_31/scene.json'
    model=read(scene)
    offset=np.subtract(model['extent'][:2],model['box'][:2])
    xy=Transformer.from_crs(4326,32618,always_xy=True).transform(*city[0]['the_geom']['coordinates'])
    pt=Point(xy-offset)
    buildings={b['bin']:Polygon(b['parts'][0][0]) for b in model['records']
               if b['kind']=='building' and b.get('bin') in ('4009797','4009053','4008898')}
    assert buildings[city[0]['bin']].covers(pt)
    out['number_test']=dict(scene=digest(scene),address_point=city[0]['addresspointid'],
                            distances_m={k:round(g.distance(pt),3)for k,g in buildings.items()})
    for test in ('a','b'):
        root = s/'r1s'/test
        output = dict(app=digest(root/'pack/index.html'),views={})
        manifest = read(root/'terrain/run.json')
        assert manifest['app']==output['app']
        for key,binid in BINS.items():
            for mode in ('survey','survey-study'):
                file,=(root/'terrain'/mode).glob('*-2024-07-01-'+key+'.json')
                row=read(file)
                for part,h in row['sha256'].items():
                    assert digest(file.with_name(file.stem+'-'+part+'.png'))==h
                assert row['focus']==row['center']
                target,=[v for v in row['rows'] if v['code']==row['focus']]
                assert target['bin']==binid
                raw=np.asarray(Image.open(file.with_name(file.stem+'-id.png')),dtype=int)
                codes=raw[:,:,:3]@[65536,256,1]
                focus=codes==row['focus']
                terrain=codes>=10000
                assert focus[240,360] and int(focus.sum())==row['counts'][str(row['focus'])]
                assert not np.any(focus&terrain)
                rows=np.flatnonzero(terrain[:,360])
                end=np.flatnonzero(focus[:,360]).max()
                r=dict(sidecar=digest(file),focus_sha=sha256(focus.tobytes()).hexdigest(),focus_px=int(focus.sum()),
                       squares=row['terrain'],visible_ids=len(np.unique(codes[terrain])),terrain_px=int(terrain.sum()),
                       central_gap_px=int(rows.min()-end-1),internal_gaps_px=int(np.diff(rows).sum()-len(rows)+1))
                if test=='b':
                    r.update(strip=digest(file.with_name(key+'-strip.png')))
                    old=s/'r1r/b/grades'/mode/file.name
                    oldimg=old.with_name(old.stem+'-id.png')
                    assert digest(oldimg)==read(old)['sha256']['id']
                    oldcodes=np.asarray(Image.open(oldimg),dtype=int)[:,:,:3]@[65536,256,1]
                    oldfocus=oldcodes==read(old)['focus']
                    y,x=np.nonzero(oldfocus&(~focus))
                    r.update(r1r_hash=digest(oldimg),r1r_lost=len(x),r1r_gained=int((focus&~oldfocus).sum()),
                             replaced_by=np.unique(codes[y,x]).tolist(),
                             replaced_box=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y) else None)
                    prior=out['runs']['a']['views'][mode+'/'+key]
                    assert r['focus_sha']==prior['focus_sha']
                output['views'][mode+'/'+key]=r
        out['runs'][test]=output
    return out


if __name__=='__main__':
    assert __debug__
    result=run(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result==read(ROOT/'results.json')
        print('R1S alias and 16 mask checks reproduced.')
