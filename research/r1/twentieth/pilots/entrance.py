"""Offline X061 frontal-plane check and competing centerline tests."""
import hashlib
import json
from pathlib import Path
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, LineString

home = Path(__file__).resolve().parent
root = Path(sys.argv[1])
prior = home.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(ll):
    projected = np.array(convert(*np.asarray(ll).T)).T
    return (projected-[a,b])/[c-a,d-b]*[x1-x0,y1-y0]+[x0,y0]


def summary(vals):
    if vals.size == 0:
        return dict(n=0)
    return dict(n=vals.size, p10_med_p90=np.percentile(vals,[10,50,90]).round(3).tolist())


def bands(samples):
    u,v,h = samples.T
    results = {}
    for z0,z1 in [(2,8),(8,16),(16,22)]:
        keep = (h>z0)&(h<=z1)&(np.abs(v)<=3)
        masks = [(u>=-16)&(u<=-6), np.abs(u)<=3, (u>=6)&(u<=16)]
        zones = [v[keep & mask] for mask in masks]
        supported = min(map(len,zones))>=5
        offsets = [np.median(zones[1])-np.median(zones[i]) for i in [0,2]] if supported else []
        results[str(z1)] = dict(west_center_east=[summary(vals) for vals in zones],
                                center_minus_control_m=np.round(offsets,3).tolist(),
                                pass_projection=bool(supported and min(offsets)>0.8),
                                by_2m=[summary(v[keep&(u>=k)&(u<k+2)]) for k in range(-16,16,2)])
    central=(np.abs(u)<=3)&(np.abs(v)<=3)&(h>2)&(h<=8)
    results['exploratory'] = dict(lowest=round(float(h[central].min()),3),
                                 count_up_to_4m=int((central&(h<=4)).sum()),
                                 count_4_to_6m=int((central&(h>4)&(h<=6)).sum()))
    return results


assert digest(home/'freeze.json')=='e37b8e7dc5a573d44e7720bb53464fd640a83bbdb93e5a1692b694d393a1cf33'
assert digest(root/'r1h-pilots/A2')=='ac2039ef8cb35a53b8c5d876fd389fe8df6ca46bc45e5bc29680bac5379b6471'
for item in read(home/'receipts.json'):
    assert item['sha256']==digest(root/'r1t-pilots'/item['key'])

scene_path = root/'r1s/b/pack/review/charlotte_st/scene.json'
scene = read(scene_path)
x0,y0,x1,y1=scene['box']
a,b,c,d=scene['extent']
convert=Transformer.from_crs(4326,scene['crs'],always_xy=True).transform
geographic=Transformer.from_crs(6347,4326,always_xy=True).transform
record, = (r for r in scene['records'] if r.get('bin')=='2009865')
wall=np.array(record['parts'][0][0])
center=(wall[25]+wall[29])/2
width=np.linalg.norm(wall[29]-wall[25])
axis=(wall[29]-wall[25])/width
normal=np.array([-axis[1],axis[0]])
scale=width/333
outside_scale=np.linalg.norm(wall[2]-wall[19])/463
east_west_center=(wall[22]+wall[0])/2
report={'scene_sha256':digest(scene_path),
        'inner_wall_width_m':round(width,3),'wall_center_xy':center.round(3).tolist(),
        'width_m':np.round(np.array([scale,outside_scale])*63,3).tolist(),
        'depth_m':np.round(np.array([scale,outside_scale])*12,3).tolist(),
        'offsets_along_wall_m':np.round([(east_west_center-center)@axis,(418.5-422)*scale],3).tolist(),
        'photo':dict(opening_fraction=round(398/953,3),lights_span_fraction=round(632/953,3),
                     apex_height_over_door_height=round((755-315)/(755-517),3),
                     center_shift_fraction=round((704-693.5)/953,3))}

polls=read(root/'r1t-pilots/poll0')
assert sorted(polls,key=lambda k:k['bin'])==sorted(read(root/'r1t-pilots/poll1'), key=lambda k:k['bin'])
assert {k['bin'] for k in polls}=={'2009865','3029665'}
bx,=(r for r in polls if r['bin']=='2009865')
p=local([float(bx['longitude']),float(bx['latitude'])])
report['poll_mark_m']={'axis':round((p-center)@axis,3),'out':round((p-center)@normal,3)}
roads=read(prior/'sixth/pilots/axes.json')
for k in ['BXDC','BXCS']:
    street,=(r for r in roads[k] if 'SUBURBAN' in str(r).upper())
    line=LineString(local(street['the_geom']['coordinates'][0]))
    report[k+'_to_east_west_midpoints_m']=[round(line.distance(Point((wall[j]+wall[i])/2)),3)
                                          for j,i in [(0,2),(19,22)]]

tree_path=root/'r1r-pilots/trees'
assert digest(tree_path)==next(x['sha256'] for x in read(prior/'eighteenth/pilots/receipts.json') if x['key']=='trees')
report['exploratory_tree_centers']= {}
for t in read(tree_path):
    v=local([float(t['longitude']),float(t['latitude'])])-center
    if np.linalg.norm(v)<25:
        report['exploratory_tree_centers'][t['tree_id']]=np.round([v@axis,v@normal],2).tolist()
returns={'9306':[],'4920':[]}
for q,folder in [('ninth/height','r1i-height'),('seventeenth/pilots','r1q-pilots')]:
    for rec in read(prior/q/'receipts.json'):
        key=rec['key']
        if not key.startswith(('L9306_','L4920_')):
            continue
        path=root/folder/key
        assert digest(path)==rec['sha256']
        las=laspy.read(path)
        keep=(np.abs(np.asarray(las.x)-593330)<=60)&(np.abs(np.asarray(las.y)-4521220)<=60)
        keep &= (las.withheld==0)&(las.return_number==1)&np.isin(las.classification,[1,6])
        h=np.asarray(las.z)-29.05
        keep &= (h>2)&(h<=22)
        if not keep.any():
            continue
        world=geographic(np.asarray(las.x)[keep],np.asarray(las.y)[keep])
        delta=local(np.array(world).T)-center
        returns[key[1:5]].append(np.column_stack([delta@axis,delta@normal,h[keep]]))
for k,v in returns.items():
    report[k]=bands(np.concatenate(v))
report['both_pass']=all(report[k]['8']['pass_projection'] for k in returns)
out=json.dumps(report,indent=2,allow_nan=False)+'\n'
if '--print' in sys.argv:
    print(out,end='')
else:
    assert out==(home/'entrance.json').read_text()
    print('Pilot geometry and archival receipts matched.')
