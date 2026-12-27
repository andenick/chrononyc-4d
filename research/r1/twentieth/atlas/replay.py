"""Replay NARA section, avenue side and terrain checks against frozen local inputs."""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parent
BINS = {'bankfront':'1017788','bankcorner':'1017788','north31':'4009053','south31':'4008898'}
# Full original image, center of hand-drawn orange ED boundaries, no registration.
MANUAL = [[2838,3432], [2927,3453], [3005,3472], [3076,3490]]
METRES_PX = 1200 * .3048 / (772 - 400)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def history(s):
    for r in read(ROOT/'sources.json'):
        if r.get('cache_full', True):
            assert digest(s/r.get('cache','r1t-atlas')/r['key'])==r['sha256']
    cache = s/'r1t-atlas'
    assert Image.open(cache/'QN-D').size == (6504,7492)
    ed = {}
    chosen=['31-71','31-72']+[f'41-{i}' for i in [63,64,65,66,67,68,101,102,103,104,105,106]]
    for k in ['MNINDEX','QNINDEX']:
        keys = re.findall(r"rowspan='\d+'>(\d+-\d+).*?rowspan='\d+'>((?:Queens|Manhattan) borough[^<]*)",
                          (cache/k).read_text(), re.S)
        for number, info in keys:
            if number not in chosen:
                continue
            assert number not in ed
            ed[number] = info
    for number, tract, block, cross in [
        (64,63,6,'32nd'),(66,63,5,'34th'),(105,61,6,'32nd'),(103,61,5,'34th')
    ]:
        line = ed['41-'+str(number)]
        assert all(t in line for t in ('31st Ave.', '33rd', cross, f'Tract {tract}', f'block: {block}'))
    for n in (71,72):
        assert all(t in ed[f'31-{n}'] for t in ('E. 15th','Union Square E.', 'Tract 50'))
    dcp = {r['street_nm']:shape(r['the_geom']) for r in read(s/'r1s-atlas/DCM')}
    model_path=s/'r1s/b/pack/review/astoria_33_31/scene.json'
    model=read(model_path)
    offset=np.subtract(model['extent'][:2],model['box'][:2])
    project=Transformer.from_crs(4326,32618,always_xy=True).transform
    lonlat = [dcp['31 Avenue'].intersection(dcp[f'{i} Street']).coords[0] for i in range(32,36)]
    local = np.array([project(*ll) for ll in lonlat])-offset
    axis = local[2]-local[0]
    axis /= np.linalg.norm(axis)
    # Check along-avenue projection independently of the true 33 Street tangent.
    next_pt = min((p for g in dcp['33 Street'].geoms for p in g.coords if p[1]>lonlat[1][1]),
                  key=lambda p:p[1])
    north = np.array(project(*next_pt))-offset-local[1]
    north /= np.linalg.norm(north)
    def delta(xy):
        x,y=np.array(xy[:2])-local[1]
        return [round(float(north[1]*x-north[0]*y),3), round(float(axis[0]*y-axis[1]*x),3)]
    poses=ROOT.parents[1]/'seventeenth/atlas/poses.json'
    checks={}
    for p in read(poses):
        if p['area']!='astoria_33_31':
            continue
        eye, target=delta(p['eye']),delta(p['target'])
        assert min(eye[0],target[0])>0 and eye[1]*target[1]<0 and (target[1]>0)==(p['key']=='north31')
        checks[p['key']]=dict(eye_xy=p['eye'][:2],target_xy=p['target'][:2],eye_m=eye,target_m=target)
    assert len(checks)==2
    d_hist = np.linalg.norm(np.diff(MANUAL,axis=0),axis=1)*METRES_PX
    d_dcp = np.linalg.norm(np.diff(local,axis=0),axis=1)
    return dict(accepted=False,design=digest(ROOT/'design.json'),sources=digest(ROOT/'sources.json'),
                scene=digest(model_path),poses=digest(poses),checks=checks,ed_boundaries={
                    k:ed[k] for k in chosen},
                crossings_32_to_35=dict(approx_px=MANUAL,scale_m_per_px=METRES_PX,lonlat=np.array(lonlat).tolist(),
                local_m=local.round(3).tolist(),map_spacing_m=d_hist.round(1).tolist(),
                dcp_spacing_m=d_dcp.round(1).tolist(),delta_m=(d_hist-d_dcp).round(1).tolist()),runs={})


def run(s):
    out=history(s)
    for test in 'abc':
        root=s/'r1t'/test
        app=digest(root/'pack/index.html')
        manifest=read(root/'terrain/run.json')
        assert manifest['app']==app
        views={}
        for key,binid in BINS.items():
            for mode in ('survey','survey-study'):
                file,=(root/'terrain'/mode).glob('*-2024-07-01-'+key+'.json')
                row=read(file)
                for part,h in row['sha256'].items():
                    assert digest(file.with_name(file.stem+'-'+part+'.png'))==h
                assert row['focus']==row['center']
                if key in out['checks']:
                    for role in ('eye','target'):
                        assert np.allclose(row[role][:2],out['checks'][key][role+'_xy'])
                target,=[v for v in row['rows'] if v['code']==row['focus']]
                assert target['bin']==binid
                codes=decoded(file)
                focus=codes==row['focus']
                terrain=codes>=10000
                assert focus[240,360] and int(focus.sum())==row['counts'][str(row['focus'])]
                assert not np.any(focus&terrain)
                rows=np.flatnonzero(terrain[:,360])
                end=np.flatnonzero(focus[:,360]).max()
                r=dict(sidecar=digest(file),focus_sha=sha256(focus.tobytes()).hexdigest(),focus_px=int(focus.sum()),
                       squares=row['terrain'],visible_ids=len(np.unique(codes[terrain])),terrain_px=int(terrain.sum()),
                       grid=digest(file.with_name(key+'-grid.png')),central_gap_px=int(rows.min()-end-1) if len(rows) else None,
                       internal_gaps_px=int(np.diff(rows).sum()-len(rows)+1) if len(rows) else None)
                old=s/'r1r/b/grades'/mode/file.name
                oldcodes=decoded(old)
                oldfocus=oldcodes==read(old)['focus']
                y,x=np.nonzero(oldfocus&(~focus))
                r.update(r1r_hash=digest(old),r1r_lost=len(x),r1r_gained=int((focus&~oldfocus).sum()),
                         replaced_by=np.unique(codes[y,x]).tolist(),
                         replaced_box=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y) else None)
                views[mode+'/'+key]=r
        out['runs'][test]=dict(app=app,views=views)
    return out


def decoded(file):
    p=file.with_name(file.stem+'-id.png')
    assert digest(p)==read(file)['sha256']['id']
    return np.asarray(Image.open(p),dtype=int)[:,:,:3]@[65536,256,1]


if __name__=='__main__':
    assert __debug__
    result=run(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result==read(ROOT/'results.json')
        print('R1T federal district, four positions and 24 terrain captures reproduced.')
