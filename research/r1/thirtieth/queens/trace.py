"""Display original OTI intensities on a metric grid. No source rasters are modified."""
from pathlib import Path
import numpy as np,json,hashlib,sys,csv
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon,LineString,Point
R=Path(__file__).parent
base=R.parents[1]
S=Path(sys.argv[1])
D=S/'r1ad-queens'
P=S/'r1ab/b/pack'
def check(path,h):
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()==h,path
 return b
design=json.loads((R/'design.json').read_bytes())
check(P/'index.html',design['app'])
scene=json.loads(check(P/'review/astoria_33_31/scene.json',json.loads((base/'twentyninth/queens/design.json').read_bytes())['scene']))
origin=np.subtract(scene['extent'][:2],scene['box'][:2])
south=np.array([v['line'][1]for v in json.loads((base/'thirteenth/atlas/plan.json').read_bytes())['segments'] if v['id']=='24511'][0])
south=south/np.linalg.norm(south)
east=np.array([-south[1],south[0]])
basis=np.array([east,south])
def scene_xy(e,n):return (np.array([e,n]).T@basis).T
def pixel(x,y):
 l,b,r,t=scene['box']
 return (x-l)*1323/(r-l),(t-y)*1331/(t-b)
def write(key,rows):
 with (D/(key+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
def draw(yr):
 rec=scene['images'][str(yr)]
 check(P/rec['path'],rec['sha256'])
 pixels=np.asarray(Image.open(P/rec['path']).convert('RGB'))
 y,x=np.mgrid[0:1000,0:800]
 # 10 px per metre, 40 m west to 40 m east, 10 through 110 m along street
 u,v=pixel(*scene_xy((x-400)/10,(y+100)/10))
 area=Image.new('RGB',(920,1090),'#f4eee0')
 area.paste(Image.fromarray(pixels[v.astype(int),u.astype(int)]),(60,50))
 d=ImageDraw.Draw(area)
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf',16)
 for x in range(-40,41,5):
  i=460+x*10
  d.text((i,24),str(x),'black',font,'mm')
  d.text((i,1066),str(x),'black',font,'mm')
  for y in range(20,101,5):
   j=y*10-50
   d.line((i,j,i,j+3),'#ed8258')
   if x==-40:d.text((33,j),str(y),'black',font,'mm')
   if x==40:d.text((885,j),str(y),'black',font,'mm')
 area.save(D/f'{yr}.png')
if __name__=='__main__':
 print(scene['box'],origin)
 for yr in [1924,1951,1996,2024]:draw(yr)
