"""R1W local references, no camera/registration adjustment."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Transformer, Geod
here=Path(__file__).resolve().parent
r1=here.parents[1]
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(here/'freeze.json')=='50d15fb23ca92e5cc3687d00eb813dbafb8e5da1aee47c6c6a582b34fc1d5aa9'
scratch=Path(sys.argv[1])
web=scratch/'r1u/viewer/pack/review/eastern_pkwy'
src=scratch/'r1w-bk'
nyc=r1/'pilots/input/nyc.json'
catalog=read(nyc)['6rrm-vxj9']['rows']
scene=read(web/'scene.json')
assert not scene['registration_accepted']
xy0,xy1=np.reshape(scene['box'],(2,2))
a,b=np.reshape(scene['extent'],(2,2))
size=np.array(scene['images']['1924']['size'])
utm=Transformer.from_crs(6347,3857,always_xy=True).transform
merc=Transformer.from_crs(4326,3857,always_xy=True).transform
gps=Transformer.from_crs(3857,4326,always_xy=True).transform
def local(q):return xy0+(q-a)/(b-a)*(xy1-xy0)
def px(q):return ((q-xy0)/(xy1-xy0)*[1,-1]+[0,1])*size-.5
def scenept(ij):return xy0+(((np.asarray(ij)+.5)/size-[0,1])*[1,-1])*(xy1-xy0)
def lnglat(p):return gps(*(a+(p-xy0)/(xy1-xy0)*(b-a)))
def delta(p,q):
    az,_,s=Geod(ellps='WGS84').inv(*lnglat(p),*lnglat(q))
    return s*np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])
points={r['number']:local(merc(*r['shape']['coordinates'])) for r in catalog}
if __name__=='__main__':
    for rec in catalog:
        p=points[rec['number']]
        print(rec['number'],rec['name'],px(p).round(1),round(np.linalg.norm(delta(points['1463'],p))))
