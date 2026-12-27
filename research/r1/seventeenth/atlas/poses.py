"""Offline screen, no alignment fitting. Uses private unchanged R1P C baseline."""
import json
from hashlib import sha256
from pathlib import Path
import sys

import laspy
import numpy as np
import shapely as sh
from pyproj import Transformer, Geod

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[1] / 'sixteenth/atlas'
FWD = Transformer.from_crs(4326,32618,always_xy=True)
INV = Transformer.from_crs(32618,4326,always_xy=True)
EDGES = dict(bankfront=[(14,13)],bankcorner=[(14,13),(9,8)],north31=[(2,1)],south31=[(5,4)])
FOCAL = 360/np.tan(np.deg2rad(27.5))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def values(a):
    return np.round(a,4).tolist()


def lidar(returns, eye, target):
    x,y,z,cl = returns.T
    near = ((x-eye[0])**2+(y-eye[1])**2 <= 16) & (cl==2)
    grade = np.median(z[near])
    assert near.sum()>=10
    data = dict(n=int(near.sum()),grade=values(np.quantile(z[near],[.1,.5,.9])))
    if data['n']>=100:
        data['local']={}
        for radius in [1,2]:
            vals=z[near&((x-eye[0])**2+(y-eye[1])**2 <= radius**2)]
            data['local'][str(radius)] = dict(n=len(vals),grade=values(np.quantile(vals,[.1,.5,.9])) if len(vals)>=10 else None)
    direction = target[:2]-eye[:2]
    length = np.linalg.norm(direction)
    a,b = direction/length
    t = a*(x-eye[0])+b*(y-eye[1])
    u = a*(y-eye[1])-b*(x-eye[0])
    h = z-grade-eye[2]
    for mode, end_h in [('level',0.),('axis',target[2]-eye[2])]:
        slope = end_h/length
        # perpendicular to optical axis or horizontal line. End exclusion by plan distance.
        along = (t+h*slope)/(1+slope**2)
        d = np.sqrt(u**2+(h-t*slope)**2/(1+slope**2))
        mask = (along>=0)&(along<=length-1)&(d<=.5)&(cl!=2)
        data[mode] = dict(n=int(mask.sum()),early=int((mask&(along<3)).sum()),
                          classes=np.bincount(cl[mask].astype(int),minlength=7).tolist(),
                          first_xy_m=values(along[mask].min()) if mask.any() else None)
    return data


def pose(cam,area,scratch,old,files):
    is_mn = area=='union_square'
    base = scratch/'r1p/c/pack/review'/area/'scene.json'
    pins = old['cameras'][area]['pins']
    assert sha(base)==pins['scene']
    doc = read(base)
    assert not doc['public'] and not doc['registration_accepted']
    origin = np.subtract(doc['extent'][:2],doc['box'][:2])
    eye,target = map(np.array,(cam['eye'],cam['target']))
    forward = (target-eye)/np.linalg.norm(target-eye)
    right = np.cross(forward,[0,0,1])
    right /= np.linalg.norm(right)
    up = np.cross(right,forward)
    f = sh.Point(eye[:2])
    surfaces = []
    for key in pins:
        if key=='scene':
            continue
        path=scratch/'r1i-streets'/key
        assert sha(path)==pins[key]
        for piece in read(path)['features']:
            if piece['geometry']['type']=='Polygon' and piece['id'].startswith('52n9'):
                g=sh.transform(sh.geometry.shape(piece['geometry']),FWD.transform,interleaved=False)
                surfaces.append(sh.transform(g,lambda v:v-origin))
    sw=sh.union_all(surfaces)
    assert sw.covers(f)
    nearby=[]
    for r in doc['records']:
        if r['kind'] not in ('building','historic'):
            continue
        for poly in r['parts']:
            geom=sh.Polygon(poly[0],poly[1:])
            if f.distance(geom)>55:
                continue
            if r['kind']=='building':
                assert r['built']<=2024
                nearby.append((r,geom))
            else:
                assert r['end']<=2024
    rec, = [r for r,g in nearby if r['bin']==cam['bin']]
    shape=np.array(rec['parts'][0][0])
    ll=INV.transform(*(eye[:2]+origin))
    az=Geod(ellps='WGS84').inv(*ll,*INV.transform(*(target[:2]+origin)))[0]%360
    out=dict(eye_ll=list(ll),heading=round(az,4),sidewalk_inset_m=round(sw.boundary.distance(f),3),
             nearest=min([round(f.distance(g),3),r['bin']] for r,g in nearby),tests=[],cloud={})
    census = scratch/'r1g/cache'/area/'2015.json'
    axis = sh.LineString([eye[:2],target[:2]])
    trees=[]
    for row in read(census):
        if row['status']!='Alive':
            continue
        xy=np.array(FWD.transform(float(row['longitude']),float(row['latitude'])))-origin
        pt=sh.Point(xy)
        trees.append([round(axis.distance(pt),3),row['tree_id'],round(f.distance(pt),3)])
    out.update(census_hash=sha(census),census_axis_nearest=min(trees),ortho_sha=sha(base.with_name('2024.webp')))
    if cam['key']=='bankcorner':
        out['photo_sha']=sha(base.with_name('Wurts-XLI.jpg'))
        u=shape[8]-shape[9]
        u/=np.linalg.norm(u)
        out['briefs']={}
        for ft,depth in [(25,100),(52,125)]:
            end=shape[13]+u*depth*.3048
            out['briefs'][str(ft)]=dict(width_diff_m=values(np.linalg.norm(shape[14]-shape[13])-ft*.3048),
                                       projected_end=values(end),corner_x=values((end-eye[:2])@right[:2]*FOCAL/((end-eye[:2])@forward[:2])+360))
    for i,j in EDGES[cam['key']]:
        a,b=shape[i],shape[j]
        line=dict(edge=[i,j],length_m=values(np.linalg.norm(b-a)),levels=[])
        points=np.linspace(a,b,103)
        for z in (1.65,rec['height']/2,rec['height']-.1):
            delta=np.column_stack([points,np.full(len(points),z)])-eye
            width=360+FOCAL*(delta@right)/(delta@forward)
            height=240-FOCAL*(delta@up)/(delta@forward)
            inside=(width>=0)&(width<720)&(height>=0)&(height<480)&(delta@forward>0)
            rays=sh.linestrings(np.stack([np.tile(eye[:2],(101,1)),eye[:2]+.999999*delta[1:-1,:2]],axis=1))
            seen=inside[1:-1].copy()
            blocked={}
            # Infinite prisms for the clearance veto, conservative for upper rays.
            for r,g in nearby:
                hit=sh.intersects(g,rays)
                if hit.any():
                    blocked[r['bin']]=int(hit.sum())
                    seen &= ~hit
            line['levels'].append(dict(z=z,x=values(width[[0,-1]]),y=values(height[[0,-1]]),
                                     inside=int(inside[1:-1].sum()),clear=int(seen.sum()),blocked=blocked))
        out['tests'].append(line)
    for stream in ['9306','4920']:
        cloud=[]
        for item in files:
            if not item['key'].startswith('L'+stream+'_'):
                continue
            if item.get('site','bank') not in ('both','bank' if is_mn else 'queens'):
                continue
            path=scratch/item['cache']/item['key']
            assert sha(path)==item['sha256']
            c=laspy.read(path)
            x,y=c.x-origin[0],c.y-origin[1]
            keep=(np.asarray(c.withheld)==0)&np.isin(c.classification,range(1,7))
            keep &= (abs(x-eye[0])<60)&(abs(y-eye[1])<60)
            cloud.append(np.column_stack([x,y,c.z,c.classification])[keep])
        out['cloud'][stream]=lidar(np.vstack(cloud),eye,target)
    return out


def main(scratch):
    assert __debug__
    old=read(PRIOR/'measurements.json')
    files=read(PRIOR/'receipts.json')
    for row in read(ROOT/'sources.json'):
        if row.get('sha256'):
            assert sha(scratch/'r1q-atlas'/row['key'])==row['sha256']
    result={r['key']:pose(r,r['area'],scratch,old,files) for r in read(ROOT/'poses.json')}
    assert set(result)==set(EDGES)
    return dict(poses=sha(ROOT/'poses.json'),definition=sha(ROOT/'design.json'),results=result,accepted=False)


if __name__=='__main__':
    result=main(Path(sys.argv[1]))
    if '--print' in sys.argv:
        print(json.dumps(result,indent=2))
    else:
        assert result==read(ROOT/'results.json')
        print('R1Q contextual pose checks reproduced.')
