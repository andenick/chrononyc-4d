"""Read unchanged 18Z OTI source pixels on a fixed virtual Library ray. No fitting."""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image
import numpy as np

folder=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
read=lambda path:json.loads(path.read_text())
q=read(folder.parents[1]/'seventeenth/pilots/poses.json')
view,=(v for v in q if v['key']=='bkFront')
source=read(folder.parents[1]/'eighth/pilots/aerials.json')
scene=read(scratch/'r1q/b/pack/review/eastern_pkwy/scene.json')
x0,y0,x1,y1=scene['box']
a,b,c,d=scene['extent']
eye=np.array(view['eye'][:2])
axis=np.array(view['target'][:2])-eye
axis/=np.linalg.norm(axis)
assert source['zoom']==18 and str(scene['crs']).endswith('3857')
tiles=[r for r in source['tiles'] if r['id'].startswith('BK-')]
years=sorted({r['id'].split('-')[1] for r in tiles})
w=2*np.pi*6378137
image=np.zeros((512,512),dtype='uint8')
r,cx=np.indices(image.shape)
mx=((cx+.5+77209*256)/(2**26)-.5)*w
my=(.5-(r+.5+98599*256)/(2**26))*w
dxy=np.stack([x0+(mx-a)*(x1-x0)/(c-a),y0+(my-b)*(y1-y0)/(d-b)],axis=-1)-eye
u=dxy@axis
v=dxy@np.array([-axis[1],axis[0]])
use=(u>=0)&(u<50)&(np.abs(v)<=4)
assert use.any() and not (use[0].any() or use[-1].any() or use[:,0].any() or use[:,-1].any())
result={}
for year in years:
    count=0
    for entry in tiles:
        _,y,i,j=entry['id'].split('-')
        if year!=y:
            continue
        tile=scratch/'r1h-pilots'/entry['id']
        assert hashlib.sha256(tile.read_bytes()).hexdigest()==entry['sha256']
        left=(int(i)-77209)*256
        top=(int(j)-98599)*256
        image[top:top+256,left:left+256]=np.asarray(Image.open(tile).convert('L'))
        count+=1
    assert count==4
    band=np.array([np.median(image[use&(u>=i)&(u<i+1)]) for i in range(50)])
    result[year]={'median_by_m':band.tolist(),'peak_changes_m':sorted((np.argsort(-np.abs(np.diff(band)),kind='stable')[:6]+1).tolist())}
    print(year,result[year]['peak_changes_m'],[round(n) for n in band[9:46]])
out=json.dumps(result,indent=2,allow_nan=False)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(out)
else:
    assert out==(folder/'approach.json').read_text()
