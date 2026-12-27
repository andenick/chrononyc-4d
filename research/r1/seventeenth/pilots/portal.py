"""Compare candidate perspective of the synthetic library facade to old street frames and to the survey hold."""
from pathlib import Path
from hashlib import sha256
import numpy as np
import json
import struct
import sys

here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
base=scratch/'r1p/c'
source=base/'pack/review/studies/bldg_bk_central_library_1941-1941.glb'
data=source.read_bytes()
n=struct.unpack_from('<I',data,12)[0]
gltf=json.loads(data[20:20+n])
assert gltf['nodes']==[{'mesh':0}]
bronze,=(p for p in gltf['meshes'][0]['primitives'] if 'bronze' in gltf['materials'][p['material']]['name'])
a=gltf['accessors'][bronze['attributes']['POSITION']]
v=gltf['bufferViews'][a['bufferView']]
assert a['type']=='VEC3' and a['componentType']==5126 and v.get('byteStride',12)==12
offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
xyz=np.frombuffer(data,dtype='<f4',offset=offset,count=3*a['count']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
pose,=(p for p in json.loads((here/'poses.json').read_text()) if p['key']=='bkFront')
out={'sha256':sha256(data).hexdigest(),'bronze_xyz_extent':[xyz.min(0).tolist(),xyz.max(0).tolist()]}
for name in ['eye','street3029665','bkFront','bkFront2017']:
    path=base/'frames'/f'bk-1951-07-01-{name}.json'
    case=pose if name.startswith('bk') else json.loads(path.read_text())
    eye=np.array(case['eye'])
    forward=np.array(case['target'])-eye
    if name=='bkFront2017':
        eye[2]=json.loads((here/'profiles.json').read_text())['bkFront']['9306']['eye_vs_model_m']
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right)
    x,y,z=np.array([right,np.cross(right,forward),forward])@(xyz-eye).T
    assert (z>0).all()
    focal=360/np.tan(np.radians(27.5))
    i,j=360+focal*x/z,240-focal*y/z
    out[name]={'bounds':np.round([i.min(),j.min(),i.max(),j.max()],2).tolist(),
               'inside':int(((i>=0)&(j>=0)&(i<720)&(j<480)).sum()),'vertices':len(z)}
print(out)
s=json.dumps(out,indent=2)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(s)
else:
    assert s==(here/'portal.json').read_text()
