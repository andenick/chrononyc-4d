"""Reobserve browser camera rays, original pixels and the WebGL upper surface."""
from argparse import ArgumentParser
from base64 import b64decode
import csv
import json
import math
from pathlib import Path
from collections import Counter

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
from shapely import contains_xy,union_all

from r1i_sightlines import HERE, RUN, YEARS, ROOT, GEOD, digest, require, project, footprint


def intersect(mesh,eye,aim):
    # Independent plane intersections and 3D barycentric tests on the exported
    # triangles. Both sides participate, including inside a building.
    a,b,c=np.moveaxis(mesh,1,0)
    u,v=b-a,c-a
    n=np.cross(u,v)
    delta=aim-eye
    def dot(x,y):
        return np.einsum('ij,ij->i',x,y)
    valid=np.abs(n@delta)>1e-10
    t=dot(n[valid],a[valid]-eye)/(n[valid]@delta)
    q=eye+t[:,None]*delta-a[valid]
    denom=dot(n[valid],n[valid])
    s=dot(np.cross(q,v[valid]),n[valid])/denom
    r=dot(np.cross(u[valid],q),n[valid])/denom
    distances=t*np.linalg.norm(delta)
    h=(s>=-1e-7)&(r>=-1e-7)&(r+s<=1+1e-7)&(distances>=.08)&(t<=1)
    return float(distances[h].min()) if h.any() else None


def verify_pose(row,sc,spec,anchor,wgs):
    eye,aim=np.array(row['eye']),np.array(row['aim'])
    angle,radius,z,look,fov=spec
    _,inverse=project(sc)
    lon,lat=inverse(*eye[:2])
    az,_,horizontal=GEOD.inv(*wgs,lon,lat)
    projection=row['projection']
    field=math.degrees(2*math.atan(1/projection[0]))
    forward=Rotation.from_quat(row['quaternion']).apply([0,0,-1])
    angular=np.linalg.norm(forward-(aim-eye)/np.linalg.norm(aim-eye))
    offset=row['grade']['z'] if row['adjusted'] else 0
    residual=max(abs((az-angle+180)%360-180),abs(horizontal-radius),abs(field-fov),
                 abs(z+offset-eye[2]),np.linalg.norm(aim-[*anchor,look]),angular)
    # Unproject the center and two quarter points at the target depth using
    # the browser matrix. Compare to a level, roll-free construction using
    # the design FOV, independent scene coordinates and WGS84 distance.
    target=np.array([*anchor,look])
    front=target-eye
    depth=np.linalg.norm(front)
    side=np.cross(front,[0,0,1])
    side/=np.linalg.norm(side)
    require(abs(projection[5]/projection[0]-900/560)<1e-10,'Camera aspect')
    for ndc in (-.5,0,.5):
        planned=target+side*ndc*depth*math.tan(math.radians(fov/2))
        vector=Rotation.from_quat(row['quaternion']).apply([ndc/projection[0],0,-1])
        actual=eye+depth*vector
        _,_,delta=GEOD.inv(*inverse(*planned[:2]),*inverse(*actual[:2]))
        residual=max(residual,delta,abs(float(planned[2]-actual[2])))
    require(residual<.001,'Camera out of tolerance '+str(residual))
    return float(residual)


def displacement(reference,render):
    a,b=[np.asarray(Image.open(p).convert('RGB')) for p in (reference,render)]
    require(a.shape==(560,900,3) and np.array_equal(a,b),'Aerial transfer')
    a,b=a.mean(axis=-1),b.mean(axis=-1)
    controls=[]
    for y,x in [(20,0),(-20,0),(0,20),(0,-20)]:
        ref=a[20:-20,20:-20]
        other=b[20+y:540+y,20+x:880+x]
        controls.append(round(float(np.corrcoef(ref.ravel(),other.ravel())[0,1]),6))
    require(max(controls)<.97 and np.isfinite(controls).all(),'Weak displacement control')
    return controls


def observations(area,layer,path):
    info=area['surveys'][layer]
    raw=b64decode(info['payload'],validate=True)
    require(digest(raw)==info['sha256'],'Wrong survey')
    xyz=np.frombuffer(raw,dtype='<i2').reshape(-1,3)
    require(len(xyz)==info['ground']+info['first'],'Provenance count')
    anchor=np.array([*area['anchor'],0])
    first=np.load(path,allow_pickle=False)
    require(np.array_equal(np.rint((first-anchor)*100),xyz[info['ground']:]),'Wrong first returns')
    return first,(xyz[:info['ground']]/100+anchor).astype(np.float32).astype(float)


def check_grade(row,ground,pose):
    if pose['spec'][2]!=1.65:
        require(row['grade'] is None and not row['adjusted'],'Unexpected grade')
        return
    dx,dy,z=ground.T
    x,y=pose['eye'][:2]
    near=z[(dx-x)**2+(dy-y)**2<=2.25]
    grade=row['grade']
    require(grade['n']==len(near) and abs(grade['z']-(np.median(near) if len(near) else 0))<1e-6,
            'Incorrect ground adjustment')
    require(not row['adjusted'] or len(near)>=5,'Unsupported local ground')


def surface(png):
    # Rows increase toward grid north, the same order as the raw GL read.
    rgb=np.asarray(Image.open(png).convert('RGB')).astype(float)
    require(rgb.shape==(1536,1536,3) and set(np.unique(rgb[:,:,2]))=={0,255},'Bad coverage')
    return np.where(rgb[:,:,2]==255,(256*rgb[:,:,0]+rgb[:,:,1])/1000-1,np.nan)


def heights(slug,area,folder,points):
    targets=union_all([footprint(r) for r in area['records'] if r.get('bin') in area['bins']
                       and r.get('height') and r.get('parts')])
    maps={k:surface(folder/(k+'.png')) for k in ('old','study')}
    for layer in ['9306','4920']:
        obs=points[layer][0]
        x,y,z=obs.T
        mask=contains_xy(targets,x,y)
        inset=contains_xy(targets.buffer(-1.5),x,y)
        xy=np.floor(((obs[:,:2]-area['anchor'])/area['span']+.5)*1536).astype(int)
        visible=np.logical_and(xy>=0,xy<1536).all(axis=1)
        # Every in-footprint return contributes either to error or to missing.
        # Never discard footprints that extend beyond the readback.
        for model,grid in maps.items():
            predicted=np.full(len(obs),np.nan)
            i,j=xy[visible].T
            predicted[visible]=grid[j,i]
            for band,part in [('inset',inset),('edge',mask&~inset),('whole',mask)]:
                use=part&np.isfinite(predicted)
                e=predicted[use]-z[use]
                yield dict(area=slug,layer=layer,model=model,band=band,observations=int(part.sum()),
                           outside=int((part&~visible).sum()),coverage=int(use.sum()),missing=int(part.sum()-use.sum()),
                           mae=round(float(np.mean(abs(e))),4),p90=round(float(np.percentile(abs(e),90)),4),
                           bias=round(float(np.mean(e)),4),accepted=False)


def verify(web,frames,earlier,out,slugs):
    require(not out.resolve().is_relative_to(ROOT),'Private QA path only')
    out.mkdir(exist_ok=True,parents=True)
    pin=json.loads((HERE/'inputs.json').read_bytes())
    raw=(web/'packet.json').read_bytes()
    require(digest(raw)==pin['payload'] and not pin['preview'],'Wrong packet')
    source=json.loads(raw)['areas']
    reports=[]
    stats=dict(public=False,accepted=False,app=digest((web/'Sightlines.html').read_bytes()),areas={})
    for slug in slugs or RUN['areas']:
        folder=frames/slug
        rec=pin['areas'][slug]
        area=source[slug]
        sc=json.loads((earlier/'full/review'/slug/'scene.json').read_bytes())
        evidence=json.loads((folder/'browser.json').read_bytes())
        require(stats['app']==evidence['app'] and not evidence['errors'],'App drift')
        for name,sha in evidence['files'].items():
            require(digest((folder/name).read_bytes())==sha,'Capture drift')
        triangles={k:np.fromfile(folder/(k+'.f32'),dtype='<f4').reshape(-1,3,3).astype(float)
                   for k in ('old','study','context')}
        rows=json.loads((folder/'frames.json').read_bytes())
        roles=Counter(r['role'] for r in rows)
        expected={(f'o{angle}',m,k) for angle in range(0,360,30)
                  for k,modes in [('9306',['old','study','points','both','section']),
                                  ('4920',['both','points','section'])] for m in modes}
        actual={(r['view'],r['mode'],r['id']) for r in rows if r['role'] in ['earlier','orbit']}
        require(actual==expected and roles['orbit']+roles['earlier']==96,'Orbit coverage')
        require(roles['pose']==6*len(RUN['areas'][slug]['poses']),'Pose coverage')
        require(roles['source']==roles['map']==4 and roles['prior']==roles['recovered']==1,'Missing controls')
        require(rows[-1]['sha256']==rows[-2]['sha256'],'Graphics loss drift')
        sheets={r['year']:r for r in rows if r['role']=='source'}
        require(sorted(sheets)==YEARS,'Missing aerial')
        shifted={}
        for year,r in sheets.items():
            reference=next((earlier/'candidate/frames'/slug).glob('*-photo-*-'+year+'.png'))
            require(digest(reference.read_bytes())==rec['photos'][year],'Changed aerial')
            shifted[year]=displacement(reference,folder/r['frame'])
        points={layer:observations(area,layer,web/(slug+'-'+layer+'.npy')) for layer in ('9306','4920')}
        fixed=set(RUN['areas'][slug]['poses'])
        require({(r['view'],r['id'],r['mode']) for r in rows if r['role']=='pose'}==
                {(key,k,m) for key in fixed for k,modes in [('9306',['study','old','both','points']),
                 ('4920',['both','points'])] for m in modes},'Missing fixed pose')
        require({r['view'] for r in rows if r['role']=='isolated'}==fixed,'Missing isolated pose')
        require(len({r['spot'] for r in rows if r['role']=='spot'})==roles['spot']>0,'Repeated elevation')
        residual=0
        diff=0
        rays={}
        hits=[]
        for row in rows:
            require(row['sha256']==evidence['files'][row['frame']] and not row['accepted'],'Stale receipt')
            if row['view'] not in rec['poses'] or row['mode']=='section':
                continue
            pose=rec['poses'][row['view']]
            check_grade(row,points[row['id']][1],pose)
            require(row['near']==.08 and row['far']==900 and row['slug']==slug,'Frustum or area mismatch')
            require(row['obstruction']==(row['context'] is not None and
                    (row['target'] is None or row['context']<row['target'])),'Incorrect obstruction')
            residual=max(residual,verify_pose(row,sc,pose['spec'],rec['anchor'],rec['wgs84']))
            for key in ['target','context']:
                model='context' if key=='context' else 'old' if row['mode']=='old' else 'study'
                cache_key=(model,*row['eye'],*row['aim'])
                if cache_key not in rays:
                    rays[cache_key]=intersect(triangles[model],np.array(row['eye']),np.array(row['aim']))
                match=rays[cache_key]
                require((match is None)==(row[key] is None),'Unexpected hit '+row['frame']+key)
                if match is not None:
                    diff=max(diff,abs(match-row[key]))
            if row['role']=='raised' or (row['role']=='pose' and row['mode'] in ('study','old')):
                hits.append({key:row[key] for key in ['view','mode','id','adjusted','target','context','nearFace','obstruction','eye','grade']})
        require(diff<.001,'Ray drift')
        reports.extend(heights(slug,area,folder,points))
        stats['areas'][slug]=dict(roles=roles,frames=len(rows),max_draws=max(r['calls'] for r in rows),
            shifted=shifted,max_pose=residual,max_ray_error=diff,rays=len(rays),views=hits,
            frame_index=evidence['files']['frames.json'],browser=digest((folder/'browser.json').read_bytes()))
        print(slug,len(rows),len(rays),'rays',residual,diff,flush=True)
    with (out/'surfaces.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(reports[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(reports)
    (out/'checks.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for key in ('web','frames','earlier','out'):
        cli.add_argument(key,type=Path)
    cli.add_argument('slugs',nargs='*')
    verify(**vars(cli.parse_args()))
