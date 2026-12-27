"""Inspect a fixed set of viewing angles against 2026-12-26 reference massing."""
from argparse import ArgumentParser
from pathlib import Path
from types import SimpleNamespace
import sys
import json
import math
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tenth/independent'))
from harness import digest
from geometry import shapes,usable,Geometry


def ordinary(root,area):
    # Same unphased special assets as ordinary 3D. A Parks point is a 24-gon.
    geom=Geometry.__new__(Geometry)
    geom.ids=[]
    meshes=[]
    for r in area['records']:
        if not usable(r):continue
        raw={**r,'id':'point'} if r.get('point') else r
        for part in shapes(root,raw,False):
            if not part.size:continue
            geom.ids.extend([r['id']]*len(part))
            meshes.append(part)
    geom.tris=np.concatenate(meshes)+[0,0,.08]
    return geom


def focus(scene,mark):
    g=scene['ground']
    x,y,e,n=scene['box']
    u,v=mark['ref']
    return np.array([x+u*(e-x)/g['width'],n-v*(n-y)/g['height'],0])


def inspect(model,scene,factor):
    offset=np.array([420/factor,-940/factor,890])
    blocked={}
    samples={}
    for mark in scene['ground']['marks']:
        center=focus(scene,mark)
        def line(target):
            camera=SimpleNamespace(ray=lambda uv:(target+offset,-offset/np.linalg.norm(offset)))
            return model.hits(camera,[.5,.5])
        hits=line(center)
        if hits:
            blocked[mark['id']]=dict(id=hits[0][0],surface_m=hits[0][1].round(5).tolist())
        if factor>=4:
            # A clear center ray need not expose even a one-metre neighborhood.
            count=sum(bool(line(center+[math.cos(i*math.pi/4),math.sin(i*math.pi/4),0])) for i in range(8))
            if count:samples[mark['id']]=count
    row=dict(offset=offset.tolist(),blocked=blocked)
    if factor>=4:row['adjacent_1m']=samples
    return row


def test(root):
    report={'index':digest(root/'index.html'),'model_date':'2026-12-26','accepted':False,'areas':{}}
    for slug in json.loads((HERE/'design.json').read_text())['centers_m']:
        f=root/'review'/slug/'scene.json'
        scene=json.loads(f.read_text())
        assert not scene['ground']['accepted'] and not scene['ground']['fitted']
        model=ordinary(root,scene)
        sweeps=[inspect(model,scene,q) for q in (1,2,3,4,5)]
        report['areas'][slug]={'scene':digest(f),'total':len(scene['ground']['marks']),'sweeps':sweeps}
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    print(json.dumps(test(p.parse_args().root),indent=2))
