"""Independent offline camera controls. Requires the prior private NOAA packets and 4 R1I city responses."""
import json
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
import laspy
from pyproj import Transformer
from shapely import transform, union_all, Point, LineString, Polygon
from shapely.geometry import shape

here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
read=lambda p:json.loads(p.read_text())
poses=read(here/'poses.json')
assert [x['key'] for x in read(here/'expect.json')['controls']]==[x['key'] for x in poses]
logs=read(here/'receipts.json')
records={}
for entry in logs:
    if entry['http']==200:
        path=scratch/entry['cache']/entry['key']
        assert sha256(path.read_bytes()).hexdigest()==entry['sha256']
        if entry['key'].startswith(('BX','BK','bes')):
            records[entry['key']]=read(path)
old=read(here.parents[1]/'ninth/height/receipts.json')
layers={}
for layer in ('9306','4920'):
    packets=[]
    for entry in old+logs:
        if not entry['key'].startswith('L'+layer+'_'):
            continue
        path=scratch/('r1i-height' if entry in old else 'r1q-pilots')/entry['key']
        assert sha256(path.read_bytes()).hexdigest()==entry['sha256']
        las=laspy.read(path)
        subset=np.zeros(len(las.x),bool)
        for x,y,xx,yy in [(593287,4521178,593365,4521259),(587135,4502908,587236,4503001)]:
            subset |= ((las.x>=x)&(las.x<=xx)&(las.y>=y)&(las.y<=yy))
        subset &= (las.withheld==0)&(las.z>=-3)&(las.z<=120)
        if subset.any():
            packets.append(np.column_stack([col[subset] for col in [las.x,las.y,las.z,las.classification,las.return_number]]))
    layers[layer]=np.concatenate(packets)
    print(layer,len(layers[layer]))

def stats(values):
    if not len(values):
        return [0]
    return [len(values)]+np.round(np.percentile(values,[10,50,90]),3).tolist()

def profile(p,eye,axis,reach,base,target,face):
    dx=p[:,:2]-eye
    u=dx@axis
    v=dx@np.array([-axis[1],axis[0]])
    radius=np.linalg.norm(dx,axis=1)
    ground=p[:,3]==2
    first=(p[:,3]==1)&(p[:,4]==1)
    def band(a,b):
        ok=(u>=a)&(u<b)&(np.abs(v)<=1.5)
        return {'ground':stats(p[ok&ground,2]),'first':stats(p[ok&first,2])}
    out={'near':stats(p[ground&(radius<=1.5),2]),'outer':stats(p[ground&(radius<=3),2]),
         'sections':{str(i):band(i,min(i+5,reach)) for i in range(0,int(np.ceil(reach)),5)}}
    if out['near'][0]:
        elev=out['near'][2]+1.65
        at=(u>1.5)&(u<reach-3)&(np.abs(v)<=.75)&first
        high=at&(p[:,2]>=elev+u*(target[2]+base-elev)/reach)
        out['aim_band']={'count':int(at.sum()),'above':int(high.sum()),'range_m':np.round([u[high].min(),u[high].max()],2).tolist() if high.any() else None}
        out['eye_vs_model_m']=round(elev-base,3)
        # Stop three metres short of the footprint. Compare rays to low elevations.
        open_band=at&(u<face-3)
        out['foreground_first']=int(open_band.sum())
        out['above_lower_ray']=int((open_band&(p[:,2]>=elev+u*(2+base-elev)/face)).sum())
        out['above_aim_ray']=int((open_band&high).sum())
        out['near_aim_ray']=int((open_band&(np.abs(p[:,2]-elev-u*(target[2]+base-elev)/reach)<.75)).sum())
    return out

def perspective(eye,target,row):
    # Local 3D camera basis, positive depth forward.
    forward=target-eye
    forward=forward/np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right=right/np.linalg.norm(right)
    up=np.cross(right,forward)
    points=np.array([[*xy,h] for poly in row['parts'] for xy in poly[0] for h in [0,row['height']]])
    X,Y,Z=np.array([right,up,forward])@(points-eye).T
    assert np.min(Z)>0
    scale=360/np.tan(np.radians(27.5))
    i=360+scale*X/Z
    j=240-scale*Y/Z
    return np.round([min(i),min(j),max(i),max(j)],2).tolist()

report={}
for area,prefix in [('charlotte_st','BX'),('eastern_pkwy','BK')]:
    sc=read(scratch/'r1p/c/pack/review'/area/'scene.json')
    x,y,r,t=sc['box'];a,b,c,d=sc['extent']
    proj=Transformer.from_crs(4326,sc['crs'],always_xy=True).transform
    inverse=Transformer.from_crs(6347,4326,always_xy=True).transform
    def to_local(uv):
        return ((np.array(proj(*uv.T)).T-[a,b])/[c-a,d-b])*[r-x,t-y]+[x,y]
    clouds={}
    for key,p in layers.items():
        q=p[p[:,0]>590000 if prefix=='BX' else p[:,0]<590000].copy()
        q[:,:2]=to_local(np.array(inverse(*q[:,:2].T)).T)
        clouds[key]=q
    def geometry(name,column='the_geom'):
        return [(transform(shape(row[column]),to_local),row) for row in records[name]]
    roads,walk,curb=[union_all([g for g,row in geometry(name)]) for name in
                    (['BXroad','BXwalk','BXcurb'] if prefix=='BX' else ['BKroadm2','BKwalk2','BKcurb2'])]
    base=sc['surveyRoof']['ground']
    for item in poses:
        if item['area']!=area:
            continue
        eye=np.array(item['eye'][:2]);target=np.array(item['target'])
        point=Point(*eye);ray=LineString([eye,target[:2]])
        axis=(target[:2]-eye)/ray.length
        ramp=min((point.distance(g),row['rampid'],row.get('geocyclora')) for g,row in geometry(prefix+'ramps'))
        out={'reach_m':round(ray.length,2),'base':base,'road_m':round(point.distance(roads),2),'walk_m':round(point.distance(walk),2),
             'curb_m':round(point.distance(curb),2),'nearest_ramp':[round(ramp[0],2),*ramp[1:]],
             'permit_zones':[row['system'] for g,row in geometry(prefix+'permits2','multipolygon') if g.covers(point)]}
        if prefix=='BX':
            out['park']={row.get('system',row.get('omppropid')):round(point.distance(g if g.geom_type=='Point' else g.boundary)*(-1 if g.covers(point) else 1),2)
                for name,col in [('BXzones','multipolygon'),('BXplay','shape'),('BXsign','point')]
                for g,row in geometry(name,col) if 'boxcar' in str(row).lower()}
        shapes=[(r['id'],union_all([Polygon(p[0],p[1:]) for p in r['parts']])) for r in sc['records'] if r.get('parts')]
        row, = [r for r in sc['records'] if r.get('bin')==item['bin']]
        extended=LineString([eye,target[:2]+axis*100])
        footprint, = [g for uid,g in shapes if uid==row['id']]
        face=point.distance(footprint.intersection(extended))
        out['first_face_m']=round(face,3)
        out['axis_face_z']=round(1.65+(target[2]-1.65)*face/ray.length,3)
        out['proxy_height']=row['height']
        out['projected_box']=perspective(np.array(item['eye']),target,row)
        out['intersections']=[(uid,round(point.distance(g.intersection(ray)),3)) for uid,g in shapes if g.intersects(ray)]
        out['within_1_5m']=[uid for uid,g in shapes if g.distance(ray)<=1.5]
        for key,p in clouds.items():
            out[key]=profile(p,eye,axis,ray.length,base,target,face)
        print(item['key'],{k:v for k,v in out.items() if k not in clouds})
        print({k:{name:v for name,v in out[k].items() if name!='sections'} for k in clouds})
        report[item['key']]=out
output=json.dumps(report,indent=2,allow_nan=False)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(output)
else:
    assert (here/'profiles.json').read_text()==output
