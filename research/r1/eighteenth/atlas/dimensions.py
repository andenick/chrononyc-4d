"""Second screen after reading NYC DOF face attributes. No registration."""
from pathlib import Path
import json
import sys

import laspy
import numpy as np
import shapely as sh
from shapely.ops import split

from analysis import ROOT, PRIOR, FT, TO_GRID, digest, read, val


def sample(v):
    return dict(n=len(v),quantiles=val(np.quantile(v,[.1,.5,.9])) if len(v)>=10 else None)


def heights(scratch,origin,building,c):
    axis = c[5]-c[0]
    axis /= np.linalg.norm(axis)
    foot = c[0]+axis*((c[2]-c[0])@axis)
    a,b = sh.Polygon([*c[:3],foot]),sh.Polygon([*c[2:6],foot])
    parts = split(b,sh.LineString([c[2]-axis,c[2]+axis*25]))
    low,high = sorted(parts.geoms,key=lambda p:p.distance(sh.Point(foot)))
    regions = {name: g.intersection(building).buffer(-1.5) for name,g in zip(('main','street_strip','back_strip'),(a,low,high))}
    assert all(g.area>0 for g in regions.values())
    result = {}
    for packet in ('4920','9306'):
        nodes = []
        for f in read(PRIOR/'sixteenth/atlas/receipts.json'):
            if not f['key'].startswith('L'+packet+'_') or f.get('site','bank') not in ('both','bank'):
                continue
            path = scratch/f['cache']/f['key']
            assert digest(path)==f['sha256']
            las = laspy.read(path)
            x,y = las.x-origin[0],las.y-origin[1]
            keep = (np.asarray(las.withheld)==0)&sh.contains_xy(building.buffer(8),x,y)
            nodes.append(np.column_stack([x,y,las.z,las.classification,las.return_number])[keep])
        x,y,z,cls,num = np.vstack(nodes).T
        grade = z[(cls==2)&~sh.contains_xy(building,x,y)]
        result[packet] = dict(grade=sample(grade))
        for k,shape in regions.items():
            ok = (num==1)&np.isin(cls,[1,6])&sh.contains_xy(shape,x,y)
            h = z[ok]-np.median(grade)
            result[packet][k] = dict(**sample(h),below10=int((h<10).sum()))
    return result


def run(scratch):
    s = scratch/'r1r-atlas'
    out = dict(design=digest(ROOT/'leg_design.json'),source=digest(ROOT/'sources.json'),accepted=False,lots={},addresses={})
    for area in ('union_square','astoria_33_31'):
        scene = scratch/'r1q/d/pack/review'/area/'scene.json'
        assert digest(scene)==read(ROOT/'results.json')['scenes'][area]
        doc = read(scene)
        origin = np.subtract(doc['extent'][:2],doc['box'][:2])
        rows = {r['bin']:r for r in doc['records'] if r.get('kind')=='building' and r.get('bin') in ['1017788','1017789','4009053','4008898']}
        for code,rec in rows.items():
            bbl=rec['bbl']
            lot, = [v for v in read(s/'TAX')+read(s/'BLK') if v['bbl']==bbl]
            xy = np.array(lot['the_geom']['coordinates'][0][0])
            c = np.array(TO_GRID.transform(*xy.T)).T-origin
            building = sh.Polygon(rec['parts'][0][0])
            lotout=[]
            for edge in read(s/'FACE'):
                if edge['bbl']!=bbl:
                    continue
                points = np.array(edge['the_geom']['coordinates'][0])
                assert len(points) in (2,3)
                points=points[[0,-1]]
                i,j = np.argmin(np.linalg.norm(xy[None,:,:]-points[:,None,:],axis=2),axis=1)
                assert np.array_equal(points,xy[[i,j]])
                length = float(edge['lot_face_length'])
                measured = np.linalg.norm(c[i]-c[j])/FT
                err = edge['lot_face_length_error']
                lotout.append(dict(i=int(i),j=int(j),error=err,dimension_ft=length,projected_ft=val(measured),
                                   delta_ft=val(measured-length) if length>0 and err=='0' else None))
            assert len(lotout)==(6 if code=="1017788" else 4)
            out['lots'][bbl] = lotout
            if code=='1017788':
                out['height'] = heights(scratch,origin,building,c)
            for ref in read(s/'AX'):
                if ref['bin']!=code:
                    continue
                point = sh.Point(np.array(TO_GRID.transform(*ref['the_geom']['coordinates']))-origin)
                out['addresses'][ref['addresspointid']] = dict(bin=code,number=ref['house_number'],
                    street=ref['street_name'],inside=bool(building.covers(point)),distance_m=val(point.distance(building)))
    assert len(out['addresses'])==9 and len(out['lots'])==4
    return out


if __name__=='__main__':
    assert __debug__
    result = run(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result==read(ROOT/'dimensions.json')
        print('Face dimension, address and height checks reproduced.')
