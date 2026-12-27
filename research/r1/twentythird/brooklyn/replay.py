"""Fixed Warren-only sensitivity experiment, not an Arch alignment fit."""
from cloud import *
from native import tile_cut,native_uv
from itertools import product
sys.path.insert(0,str(r1/'thirteenth/brooklyn'))
from bases import load

assert sha(here/'marks.json')=='795b1a4b66f1bb3e1723bacaf4531aca3376a2d4ef2548341a6b3a59f68c96af'
marks=read(here/'marks.json')
m=marks['1648']
arch=read(r1/'thirteenth/brooklyn/results.json')['images']['1924']
assert arch['sha256']==sha(web/'1924.webp')
ref,inv,_,meshes=load(scratch/'r1l/c/pack')
assert ref['extent']==scene['extent'] and ref['box']==scene['box']
anchor=np.array(inv.centroid.coords[0])
t=np.unique(meshes['study'].reshape(-1,3),axis=0)
top=t[t[:,2]==t[:,2].max()]
assert abs(top[0,2]-29.6)<.001
crown=np.array([delta(anchor,p[:2])for p in top])
center=crown[crown[:,1]>=crown[:,1].max()-.01].mean(axis=0)
out=dict(accepted=False,public=False,exposure_confirmed=False,scene=sha(web/'scene.json'),nyc=sha(nyc),observed=arch,candidates={},modern={},transfer={})
for k in ['1648','1454','1509','70','1463']:
    _,origin,pins=tile_cut(k)
    out['candidates'][k]=dict(local=points[k],review=px(points[k]),origin=origin,tiles=pins)
assert set(out['candidates']['1648']['tiles'])==set(out['candidates']['1463']['tiles'])

def map_point(label):
    uv=np.array(out['candidates']['1648']['origin'])+m[label]
    return local((uv+.5-2**25)*np.array([1,-1])*(2*np.pi*6378137)/(2**26))
base,tip=map_point('base'),map_point('tip')
offset=delta(base,tip)
height=m['height_ft']*.3048
def angle(v):return np.degrees(np.arctan2(v[0],v[1]))
def compare(v,receiver,arch_receiver):
    projected=center+v*(29.6+arch_receiver)/(height+receiver)
    p=np.array(arch['tip'])
    z=p-projected
    return dict(projected=projected,observed_minus_projection=z,norm_m=np.linalg.norm(z),
                length_difference_m=np.linalg.norm(p-center)-np.linalg.norm(projected-center),
                angle_difference_deg=angle(p-center)-angle(projected-center),
                apparent_minus_projection=np.array(arch['relative_EN'])-projected)

out['warren']=dict(base=px(base),tip=px(tip),offset_m=offset,length_m=np.linalg.norm(offset),base_shift_m=delta(points['1648'],base),
                    direction_deg=angle(offset),height_m=height,level_solar_elevation_deg=np.degrees(np.arctan2(height,np.linalg.norm(offset))),
                    hypothetical_solar_azimuth_deg=(180+angle(offset))%360,crown_EN=center)
out['transfer']['flat']=compare(offset,0,0)
for lo,hi in [('base','alternative_upper'),('alternative_lower','tip'),('alternative_lower','alternative_upper')]:
    out['transfer'][lo+'_'+hi]=compare(delta(map_point(lo),map_point(hi)),0,0)
predictions=[]
for x,y,z,h in product([-2,0,2],repeat=4):
    vec=delta(scenept(px(base)+[x,y]),scenept(px(tip)+[z,h]))
    predictions.append(compare(vec,0,0)['projected'])
out['stress_xy_span']=np.ptp(predictions,axis=0)

for layer in ['9306','4920']:
    cl=cloud(layer)
    stats=out['modern'][layer]={'packet_count':len(dict(plan(layer)))}
    for k in keys:
        for dx in [0,-10,10]:
            q=points[k]+[dx,0]
            dist=np.linalg.norm(cl[:,:2]-q,axis=1)
            ground=cl[(dist>2.5)&(dist<=5)&(cl[:,3]==2),2]
            first=cl[(dist<=2.5)&(cl[:,3]==1)&(cl[:,4]==1),2]
            if not len(ground) or not len(first):
                stats[f'{k}_{dx}']=dict(ground=len(ground),n=len(first))
                continue
            z0=np.median(ground)
            stats[f'{k}_{dx}']=dict(ground=len(ground),base=z0,n=len(first),above3=int(sum(first-z0>3)),highest=first.max()-z0)
            if k=='1648' and not dx:
                z=cl[(np.linalg.norm(cl[:,:2]-(q+tip-base),axis=1)<=2)&(cl[:,3]==2),2]
                stats['receiver_n']=len(z)
                if len(z):
                    stats['receiver_delta']=z0-np.median(z)
                    out['transfer'][layer]=compare(offset,stats['receiver_delta'],.31)
def norm(x):
    if isinstance(x,dict):return {k:norm(v) for k,v in x.items()}
    if isinstance(x,np.ndarray):return x.round(4).tolist()
    if isinstance(x,float):return round(x,4)
    return x
print(json.dumps(norm(out),indent=1))

import csv
import gzip
for rec in read(here/'receipts.json'):
    assert rec['public'] is False
    if rec['sha256']:assert sha(src/rec['key'])==rec['sha256']
for plate in read(here/'plates.json'):
    path=src/plate['id']
    assert sha(path)==plate['sha256']
    w,h=Image.open(path).size
    if plate.get('rotate',0)%180:w,h=h,w
    u,v,x,y=plate['box']
    assert 0<=u<x<=w and 0<=v<y<=h
assert 'the southern end of the west mound' in gzip.decompress((src/'park96searchtext.txt.gz').read_bytes()).decode()
assert '1951' in read(src/'item')['description']
assert '17\'6"' in next(r['dimen'] for r in read(src/'objects') if r['number']=='1648')
assert out['modern']['9306']['1648_0']['above3']>=5
assert out['modern']['4920']['1648_0']['above3']<5
assert out['modern']['9306']['1648_-10']['highest']>out['modern']['9306']['1648_0']['highest']
assert np.all(out['stress_xy_span']>25)
rows=list(csv.DictReader((here/'review.csv').open()))
ids={r['id']for r in csv.DictReader((scratch.parent/'ChronoNYC-Program/coverage.csv').open())}
assert all(r['id'] in ids and r['status']=='open' for r in rows)
assert norm(out)==read(here/'results.json')
