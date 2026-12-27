"""Show frozen local orthophoto band tests without shifting the evidence."""
import sys,hashlib,csv,json,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Point,Polygon,LineString,shape
from shapely.ops import unary_union
import shapely as sh
R=Path(__file__).resolve().parent
A=R.parents[1]
D=Path(sys.argv[1])/'r1ae-queens'
S=D.parent
P=S/'r1ad/c/pack'
Q=S.parent/'ChronoNYC-R1AD/QA'
design=json.loads((R/'design.json').read_bytes())
def read(p,h):
 b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==h,p
 return b
def write(k,rows):
 with (D/(k+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,rows[0],lineterminator='\n')
  w.writeheader();w.writerows(rows)
read(P/'index.html',design['app'])
scene=json.loads(read(P/'review/astoria_33_31/scene.json',design['scene']))
o=np.subtract(scene['extent'][:2],scene['box'][:2])
south=np.array([x['line'][1]for x in json.loads((A/'thirteenth/atlas/plan.json').read_bytes())['segments']if x['id']=='24511'][0])
south=south/np.linalg.norm(south)
basis=np.array([[-south[1],south[0]],south])
def plan(x,y):return tuple(basis@np.vstack([x,y]))
def grid(yr):
 image=scene['images'][str(yr)]
 p=P/image['path']
 read(p,image['sha256'])
 rgb=np.array(Image.open(p).convert('RGB'))
 v,u=np.mgrid[:1180,:900]
 xx,yy=(u-220)/8,(v-960)/8
 x,y=np.einsum('ji,jkl->ikl',basis,np.array([xx,yy]))
 l,b,r,t=scene['box']
 col=((x-l)*rgb.shape[1]/(r-l)).astype(int)
 row=((t-y)*rgb.shape[0]/(t-b)).astype(int)
 img=Image.fromarray(rgb[row,col])
 d=ImageDraw.Draw(img)
 f=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf',14)
 for j in range(-115,26,5):
  for i in range(-25,85,5):
   c=220+i*8;r=960+j*8
   d.point((c,r),'#fd9945')
   d.point((c,r+1),'#fd9945')
   if j==-115 or j==25:d.text((c,r),str(i),'white',f,'mm',stroke_width=1,stroke_fill='black')
   if i==-25 or i==80:d.text((c,r),str(j),'white',f,'mm',stroke_width=1,stroke_fill='black')
 img.save(D/(str(yr)+'.png'))
if __name__=='__main__':
 for yr in (1924,1951,1996,2024):grid(yr)
