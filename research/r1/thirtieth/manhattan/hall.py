import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
def read(p):return json.loads(p.read_bytes())
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
root=Path(sys.argv[1])
K=root/"r1ab/b/pack"
s=read(K/'review/union_square/scene.json')
q=next(x for x in s['records'] if x.get('bin')=='1017839')['parts'][0][0]
x0,y0,x1,y1=s['box']
out=Image.new('RGB',(1300,335))
d=ImageDraw.Draw(out)
for i,y in enumerate(['1924','1947','1951','1996','2024']):
 r=s['images'][y]
 f=K/r['path']
 assert h(f)==r['sha256']
 im=Image.open(f).convert('RGB')
 crop=lambda x,y:((x-x0)/(x1-x0)*im.width,(y1-y)/(y1-y0)*im.height)
 a,b=crop(90,99)
 c,e=crop(190,-18)
 v=im.crop((a,b,c,e)).resize((260,304))
 out.paste(v,(260*i,0))
 d.line([(260*i+(crop(x,y)[0]-a)/(c-a)*260,(crop(x,y)[1]-b)/(e-b)*304) for x,y in q],fill='#fdd044',width=1)
 d.text((260*i+12,310),y+'  |  modern outline')
out.save(root/'r1ad-manhattan'/'hall.jpg',quality=95)

from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import translate
assert '5zhs-2jue-76579-0' in s['masks']['1924']['affected']
g=Polygon(q)
mask=unary_union([Polygon(r) for r in s['masks']['1924']['rings']])
err=s['images']['1924']['original_window_rmse']
print('Footprint and intersection m2',g.area,mask.intersection(g).area)
for dx,dy in [(0,0),(0,err),(0,-err),(err,0),(-err,0)]:
    print(dx,dy,round(mask.intersection(translate(g,dx,dy)).area/g.area,4))
print('Northwest and southwest points',q[9],q[6])
