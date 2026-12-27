"""R1AB source, frontage and field-size checks. Offline. No georeferencing."""
from pathlib import Path
from hashlib import sha256
import json
import sys
from PIL import Image
from shapely import Point, Polygon
from shapely.ops import nearest_points

D = Path(__file__).resolve().parent
S = Path(sys.argv[1])
cache = S/'r1ab-manhattan'
read = lambda p: json.loads(p.read_bytes())
digest = lambda p: sha256(p.read_bytes()).hexdigest()
archive = [read(p) for p in sorted(cache.glob('*.log'))]
for r in archive:
    assert r['sha256']==digest(cache/r['id'])
for plate in read(D/'plates.json'):
    source=next(r for r in archive if r['id']==plate['id'])
    assert source['status']==200 and source['sha256']==plate['sha256']
    assert source['url']==plate['url']
    assert plate['box']==[0,0,*Image.open(cache/plate['id']).size]
for name,key in [('r1l-atlas','RA120'),('r1m-atlas','BR3-119')]:
    item=read(S/name/(key+'.json'))
    assert item['sha256']==digest(S/name/key)
    archive.append(item)
P=S/'r1aa/c/pack'
f=P/'review/union_square/scene.json'
scene=read(f)
frames=[S/'r1j/frames/union_square'/(key+'.jpg') for key in
        ['002-map-1924','010-map-2024','017-time-2026-12-26','027-art-1942.1471']]
files=[P/'index.html',f,*frames]
for year in ['1924','1951','1996','2024']:
    r=scene['images'][year]
    path=P/r['path']
    assert digest(path)==r['sha256']
    assert Image.open(path).size==(1460,1520)
    files.append(path)
sources={str(p.relative_to(S)):digest(p) for p in files}
rows={r['id']:r for r in scene['records']}
anchor=Point(rows['6rrm-vxj9-1676-0']['point'])
tenth=read(D.parents[1]/'tenth/atlas/anchors.json')['washington']
assert list(anchor.coords[0])==tenth['xy'] and tenth['historic_xy'] is None
l,b,r,t=scene['box']
pixel=lambda p: [round((p.x-l)*1460/(r-l),1),round((t-p.y)*1520/(t-b),1)]
landmarks={}
for tag in ('152123','170387','1295940','821328','2537'):
    rec=rows['5zhs-2jue-'+tag+'-0']
    g=Polygon(rec['parts'][0][0],rec['parts'][0][1:])
    pt=nearest_points(anchor,g)[1]
    landmarks[rec['bin']]=dict(address=rec['address'],bbl=rec['bbl'],year=rec['built'],
            near_pixel=pixel(pt),near_m=round(pt.distance(anchor),2))
# R1W dark spot is an image test only. Compare angular field scale using
# scene axes. Keep axes anisotropic and do not force a transform onto a scan.
u,v=pixel(anchor)
dx=(731-u)*(r-l)/1460
dy=(v-1039)*(t-b)/1520
assert dx>28 and dy < -28
probe=dict(modern_pixel=pixel(anchor),dark_spot=[731,1039],
           nominal_difference_m=[round(dx,2),round(dy,2)],field_width_m=56)
# Native n82 visual readings. Uncertainty is a bracketing exercise only.
dimensions=Image.open(cache/'st82.jpg').size
assert dimensions==(1793,3008)
head=[490,530]
joint=[1460,1530]
foot=[2360,2460]
lo=(joint[0]-head[1])/(foot[1]-joint[0])
hi=(joint[1]-head[0])/(foot[0]-joint[1])
profile=dict(head_y=head,joint_y=joint,foot_y=foot,ratio=[round(lo,3),round(hi,3)])
assert lo<1<hi and lo<4.1148/3.9624<hi
blocked=[dict(url='https://www.loc.gov/resource/sn83030213/1856-07-05/ed-1/?fo=json',
              status=403,sha256=None,note='No usable item. No copy or retry.')]
out=dict(blocked=blocked,archive=archive,sources=sources,landmarks=landmarks,probe=probe,profile=profile)
dest=D/'receipts.json'
if '--record' in sys.argv:
    dest.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
else:
    assert read(dest)==out
print(len(archive),'archive records,',len(files),'app files',landmarks,probe,profile)
