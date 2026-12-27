"""Independent fixed-station tests. Local caches only. No survey or access acceptance."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import laspy
import numpy as np
from pyproj import Transformer
from shapely import Polygon, Point, LineString, transform, union_all
from shapely.geometry import shape

here = Path(__file__).resolve().parent
scratch = Path(sys.argv[1])
prior = here.parents[1]/'seventeenth/pilots'
pack = scratch/'r1q/b/pack'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
num = lambda v: round(float(v), 3)
pose = read(here/'pose.json')
bk, = (v for v in read(prior/'poses.json') if v['key']=='bkFront')
assert not read(here/'expect.json')['approval']
assert sha(scratch/'r1h-pilots/A2') == 'ac2039ef8cb35a53b8c5d876fd389fe8df6ca46bc45e5bc29680bac5379b6471'

data = {}
for receipt in read(here/'receipts.json'):
    path = scratch/'r1r-pilots'/receipt['key']
    assert sha(path) == receipt['sha256']
    if receipt['key'] not in ('school1922','guide','access','admit'):
        data[receipt['key']] = read(path)
for name in ['pre','2019','2020','2021']:
    r, = data[name]
    assert (r['bin'], r['bbl'], r['accessibility']) == ('2009865','2029390045','Not Accessible')
assert 'X061 - 1550 CROTONA PARK EAST - No Accessibility' in (scratch/'r1r-pilots/guide').read_text()
assert 'March  3,  1920,  for  a  48-room  school' in (scratch/'r1r-pilots/school1922').read_text()
report = {'change_order_docs':len(data['chdates']),
          'doc_dates':[min(r['change_order_document_date'] for r in data['chdates']),
                       max(r['change_order_document_date'] for r in data['chdates'])]}
logs = read(prior/'receipts.json')
for row in logs:
    if row['key'] in ('BXwalk','BXroad','BXplay','BXzones','BXpermits2','BXcurb'):
        path = scratch/row['cache']/row['key']
        assert sha(path)==row['sha256']
        data[row['key']] = read(path)

# Retain unwithheld returns in roughly 100 m boxes surrounding each station pair.
layers = {'9306':[], '4920':[]}
old = read(here.parents[1]/'ninth/height/receipts.json')
for r in old+logs:
    if not r['key'].startswith(('L9306_','L4920_')):
        continue
    path = scratch/('r1i-height' if r in old else 'r1q-pilots')/r['key']
    assert sha(path)==r['sha256']
    las = laspy.read(path)
    keep = np.zeros(len(las.x),bool)
    for x,y in [(593330,4521220),(587180,4502960)]:
        keep |= (np.abs(np.asarray(las.x)-x)<=60)&(np.abs(np.asarray(las.y)-y)<=60)
    keep &= (las.withheld==0)&(las.z>=-3)&(las.z<=120)
    if keep.any():
        layers[r['key'][1:5]].append(np.column_stack([v[keep] for v in
            [las.x,las.y,las.z,las.classification,las.return_number]]))
layers = {k:np.concatenate(v) for k,v in layers.items()}

def triangles(path):
    raw = path.read_bytes()
    n = struct.unpack_from('<I',raw,12)[0]
    gltf = json.loads(raw[20:20+n])
    assert gltf['nodes']==[{'mesh':0}]
    def read_attribute(i):
        a=gltf['accessors'][i]
        v=gltf['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        off=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(raw, {5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],
                             count=a['count']*(3 if a['type']=='VEC3' else 1), offset=off).reshape(-1,3)
    parts=[]
    for primitive in gltf['meshes'][0]['primitives']:
        q=read_attribute(primitive['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        parts.append(q[read_attribute(primitive['indices'])])
    return np.concatenate(parts)

def cast(tri,origin,direction):
    a,b,c=tri.transpose(1,0,2)
    v=b-a
    w=c-a
    p=np.cross(direction,w)
    det=(p*v).sum(1)
    good=np.abs(det)>1e-8
    s=origin-a
    q=np.cross(s,v)
    det=np.where(good,det,1)
    u=(s*p).sum(1)/det
    v=(direction*q).sum(1)/det
    t=(w*q).sum(1)/det
    return t[good & (u>=0) & (v>=0) & (u+v<=1) & (t>=0)]

def station(points):
    dv=points[:,:2]-eye[:2]
    u=dv@axis
    v=dv@np.array([-axis[1],axis[0]])
    z=points[:,2]
    def sample(d):
        use=(points[:,3]==2)&((u-d)**2+v**2<=1)
        return [int(use.sum())]+(np.round(np.percentile(z[use],[10,50,90]),3).tolist() if use.sum()>=3 else [])
    disks=[sample(d) for d in range(int(face)+1)]
    values={'disks':disks,'short':{str(k):sample(face-k) for k in [2,4,6]}}
    if disks[0][0]<3 or values['short']['2'][0]<3:
        return values
    start=disks[0][2]+1.65
    end=values['short']['2'][2]
    select=(points[:,3]==1)&(points[:,4]==1)&(u>=2)&(u<=face-2)&(np.abs(v)<=.75)
    values['rise']=num(end-disks[0][2])
    values['eye_vs_base']=num(start-base)
    values['near_face_vs_base']=num(end-base)
    values['first']=int(select.sum())
    values['first_band'] = []
    for i in range(2, int(face), 4):
        ok=select&(u>=i)&(u<i+4)
        values['first_band'].append([i,int(ok.sum())]+(np.round(np.percentile(z[ok]-start,[10,50,90]),3).tolist() if ok.any() else []))
    if face > 45:
        # Exploratory intervals selected after inspecting the 2017 profile.
        def median(near,far):
            s=[v[2] for v in disks[near:far+1] if v[0]>=3]
            return num(np.median(s)) if s else None
        values['bands']=[median(i,j) for i,j in [(9,11),(14,16),(20,22),(27,29),(38,40),(44,46)]]

    for h in [1.0,float(target[2])]:
        residual=z-start-(end+h-start)*u/face
        values[f'height_{h}']={'above':int((select&(residual>=0)).sum()),
                               'within_0_5':int((select&(np.abs(residual)<=.5)).sum())}
    return values

def revised(pose_z):
    origin=eye.copy()
    origin[2]=pose_z
    facing=target-origin
    facing/=np.linalg.norm(facing)
    rise=np.cross(lateral,facing)
    def row_of(distance,height):
        vec=np.r_[axis*distance,height-pose_z]
        return num(240-f*np.dot(rise,vec)/np.dot(facing,vec))
    # Pixel centre at 360.5,240.5 for comparison with a 720 by 480 raster.
    ray=facing+.5/f*(lateral-rise)
    line=LineString([origin[:2],origin[:2]+ray[:2]*100])
    plane=Point(origin[:2]).distance(plan.intersection(line))/np.linalg.norm(ray[:2])
    result={'eye_z':pose_z,'proxy_360_240_m':num(plane),'glb_360_240_m':num(cast(tri,origin,ray).min()),
            'proxy_base_row':row_of(face,0),'proxy_top_row':row_of(face,row['height'])}
    if view==bk:
        result['glb_2_short_row']=row_of(face-2,1.90)
        result['2017_2_short_row']=row_of(face-2,.23)
    return result

for view in [pose,bk]:
    scene=read(pack/'review'/view['area']/'scene.json')
    row,=(r for r in scene['records'] if r.get('bin')==view['bin'])
    x0,y0,x1,y1=scene['box']
    a,b,c,d=scene['extent']
    convert=Transformer.from_crs(4326,scene['crs'],always_xy=True).transform
    geographic=Transformer.from_crs(6347,4326,always_xy=True).transform
    def local(uv):
        return (np.array(convert(*uv.T)).T-[a,b])/[c-a,d-b]*[x1-x0,y1-y0]+[x0,y0]
    eye=np.array(view['eye'])
    target=np.array(view['target'])
    axis=target[:2]-eye[:2]
    reach=np.linalg.norm(axis)
    axis/=reach
    direction=target-eye
    direction/=np.linalg.norm(direction)
    lateral=np.cross(direction,[0,0,1])
    lateral/=np.linalg.norm(lateral)
    up=np.cross(lateral,direction)
    point=Point(eye[:2])
    beam=LineString([eye[:2],eye[:2]+axis*100])
    shape_for=lambda record:union_all([Polygon(part[0],part[1:]) for part in record['parts']])
    plan=shape_for(row)
    face=point.distance(plan.intersection(beam))
    route=LineString([eye[:2],eye[:2]+axis*face])
    base=scene['surveyRoof']['ground']
    corners=np.array([[*p,h] for part in row['parts'] for p in part[0] for h in [0,row['height']]])
    u,v,w=np.array([lateral,up,direction])@(corners-eye).T
    assert w.min()>0
    f=360/np.tan(np.radians(27.5))
    px=360+f*u/w
    py=240-f*v/w
    rec={'face':num(face),'base':base,'proxy_center_m':num(face/np.linalg.norm(direction[:2])),
         'bounds':np.round([px.min(),py.min(),px.max(),py.max()],2).tolist(),
         'others_within_1_5m':[r['id'] for r in scene['records'] if r.get('parts') and r!=row and shape_for(r).distance(route)<=1.5]}
    if view==pose:
        for name,col,idcol in [('BXzones','multipolygon','omppropid'),('BXpermits2','multipolygon','system'),
                               ('BXplay','shape','system'),('BXwalk','the_geom','source_id'),
                               ('BXroad','the_geom','source_id'),('BXcurb','the_geom','source_id')]:
            gs=[(transform(shape(r[col]),local),r.get(idcol)) for r in data[name]]
            rec[name]={'inside':[id for g,id in gs if g.contains(point)],
                       'nearest':min((num(point.distance(g.boundary if g.contains(point) else g)),id) for g,id in gs)}
        trees=[]
        for tree in data['trees']:
            xy=local(np.array([[float(tree['longitude']),float(tree['latitude'])]]))[0]
            trees.append([num(Point(xy).distance(route)),tree['tree_id'],tree['status'],tree.get('spc_latin'),tree['tree_dbh'],tree['created_at'][:10],num((xy-eye[:2])@axis)])
        rec['nearest_trees']=sorted(trees)[:3]
        src={'path':row['mesh'],'sha256':row['mesh_sha256']}
    else:
        src,=(s for s in row['studies'] if s['year']==1941)
    assert sha(pack/src['path'])==src['sha256']
    tri=triangles(pack/src['path'])
    rec['glb_sha']=src['sha256']
    rec['glb_center_m']=num(cast(tri,eye,direction).min())
    rec['glb_highest_below_base_plus_4']={}
    for step in np.arange(-8,.51,.5):
        origin=np.r_[eye[:2]+axis*(face+step),4]
        distances=cast(tri,origin,[0,0,-1])
        rec['glb_highest_below_base_plus_4'][str(step)]=num(4-distances.min()) if len(distances) else None
    for key,cloud in layers.items():
        p=cloud[cloud[:,0]>590000 if view==pose else cloud[:,0]<590000].copy()
        p[:,:2]=local(np.array(geographic(*p[:,:2].T)).T)
        rec[key]=station(p)
    # After the disk audit, use the driver's separate 1.5 m station estimate.
    driver=read(here.parent/'section/profile.json')[view['key']]
    rec['projection']=[revised(1.65),revised(driver['relative'])]
    report[view['key']]=rec

out=json.dumps(report,indent=2,allow_nan=False)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(out)
else:
    assert (here/'stations.json').read_text()==out
