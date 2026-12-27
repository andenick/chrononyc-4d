"""Offline, read-only replay from three private source caches. Print JSON."""
import hashlib
import json
import math
from pathlib import Path
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely import transform
from shapely.geometry import Point, shape

HERE = Path(__file__).resolve().parent
ANCHORS = {'MN':(-73.98991958799344,40.736447153724995),
           'BK':(-73.96811083443933,40.67224687991936)}
POSES = {'MN':[(45,30),(30,38),(30,27),(90,90),(210,18)],
         'BK':[(315,40),(315,60),(315,72)]}
# R1H Atlas square and R1I height window. No further sourcing.
SOURCES = {'MN':('r1h-atlas', HERE.parents[1]/'eighth/atlas/receipts.json'),
           'BK':('r1i-height', HERE.parent/'height/receipts.json')}


def checked(path, rec):
    if hashlib.sha256(path.read_bytes()).hexdigest() != rec['sha256']:
        raise ValueError(f'Digest mismatch {path}')
    return path


def coords(site):
    x,y = ANCHORS[site]
    return Transformer.from_crs(4326, f'+proj=aeqd +lon_0={x} +lat_0={y} +ellps=WGS84 +units=m',
                                always_xy=True)


def ray(deg):
    return np.array([math.sin(math.radians(deg)),math.cos(math.radians(deg))])


def returns(root, site, layer):
    folder, index = SOURCES[site]
    recs = {r['key']:r for r in json.loads(index.read_text())}
    def file(k):
        return checked(root/folder/k,recs[k])
    srs = json.loads(file('EPT'+layer).read_bytes())['srs']
    assert (srs['horizontal'],srs['vertical'])==('6347','5703')
    data=[]
    for k in sorted(recs):
        if not k.startswith('L'+layer+'_'):
            continue
        q = laspy.read(file(k))
        assert len(q.points)==recs[k]['count']
        x,y,z = np.asarray(q.x),np.asarray(q.y),np.asarray(q.z)
        valid = (np.asarray(q.withheld)==0) & (z>=-3)
        if site=='MN':
            valid &= (abs(x-585287)<44) & (abs(y-4509992)<44) & (z<=70)
        else:
            valid &= (x>=587147) & (x<=587282) & (y>=4502791) & (y<=4502956) & (z<=120)
        if valid.any():
            data.append(np.column_stack((x[valid],y[valid],z[valid],
                        np.asarray(q.classification)[valid],np.asarray(q.return_number)[valid])))
    p=np.concatenate(data)
    inv=Transformer.from_crs(6347,4326,always_xy=True)
    p[:,0],p[:,1]=coords(site).transform(*inv.transform(p[:,0],p[:,1]))
    return p


def sample(points,az,r):
    xy=points[:,:2]
    m=(abs(xy@ray(az+90))<1.5)&(abs(xy@ray(az)-r)<1)
    g=points[m&(points[:,3]==2),2]
    h=points[m&(points[:,3]==1)&(points[:,4]==1),2]
    rec={'n':len(g),'first_n':len(h)}
    if len(g):
        rec.update(zip(['p10','median','p90'],[round(float(t),3) for t in np.percentile(g,[10,50,90])]))
    if len(h):
        rec['first_p90']=round(float(np.percentile(h,90)),3)
    return rec


def survey(root,site,layer):
    p=returns(root,site,layer)
    sections = ([(315,r) for r in range(38,85,2)] if site=='BK' else
                [(30,r) for r in range(6,41,2)] + [(45,r) for r in [6,8,10,28,32,34]])
    rows={f'{site}_{az:03}_{r}':sample(p,az,r) for az,r in sorted(set(POSES[site]+sections))}
    return rows


def angles(rows):
    top=rows['BK_315_44']['median']
    out={}
    for r in [60,72]:
        eye=rows['BK_315_'+str(r)]['median']+1.65
        pitch=math.atan2(11-1.65,r)
        a=math.atan2(top-eye,r-44)
        flat=math.atan2(-1.65,r-44)
        focal=450/math.tan(math.radians(55/2))
        def row(t):
            return round(280-focal*math.tan(t-pitch),1)
        out[str(r)]={'eye_m':round(eye,3),'ground_deg':round(math.degrees(a),3),
                     'flat_deg':round(math.degrees(flat),3),'ground_row':row(a),'flat_row':row(flat)}
    return out


def locate(raw,site):
    t=coords(site)
    def shapes(key,field,id_key):
        result=[]
        for r in json.loads((raw/key).read_bytes()):
            q=transform(shape(r[field]),t.transform,interleaved=False)
            assert q.is_valid
            result.append((r[id_key].split('.')[0],q))
        return result
    curbs=shapes(site+'curb2','the_geom','source_id')
    roads=shapes(site+'roadm2','the_geom','source_id')
    permits=shapes('permit','multipolygon','cemsid') if site=='MN' else []
    play=shapes('play','shape','system') if site=='MN' else []
    result={}
    for angle,r in POSES[site]:
        p=Point(r*ray(angle))
        d,curb=min((p.distance(g),id_) for id_,g in curbs)
        coord=t.transform(p.x,p.y,direction='INVERSE')
        rec={'wgs84':[round(x,9) for x in coord], 'curb':curb,'curb_m':round(d,3),
             'road':next((k for k,g in roads if g.covers(p)),None)}
        if site=='MN':
            rec.update(permit=sorted(k for k,g in permits if g.covers(p)),
                       play=any(g.covers(p) for k,g in play))
        result[f'{site}_{angle:03}_{r}']=rec
    return result


def measure(root):
    raw=root/'r1i-views'
    for r in json.loads((HERE/'receipts.json').read_text()):
        if r.get('sha256'):
            checked(raw/r['key'],r)
    result={'accepted':False,'public':False,'poses':{},'building':{},'angles':{},'profiles':{}}
    for x in json.loads((raw/'bes').read_text()):
        result['building'][x['bin'].split('.')[0]] = {
            k:round(float(x[k])*0.3048,4) for k in ('z_grade','z_floor')}
    for site in POSES:
        result['poses'].update(locate(raw,site))
    for layer in ['9306','4920']:
        rows={}
        for site in POSES:
            rows.update(survey(root,site,layer))
        result['profiles'][layer]=rows
        result['angles'][layer]=angles(rows)
    return result


if __name__=='__main__':
    print(json.dumps(measure(Path(sys.argv[1])),indent=2,allow_nan=False))
