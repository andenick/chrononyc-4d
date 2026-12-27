"""Private source-only review panels. Set integer 0..3 to emit JPEG to stdout. No fitting."""
import json,sys,csv
from pathlib import Path
from PIL import Image, ImageDraw
from pyproj import Transformer
from hashlib import sha256
from math import ceil

HERE=Path(__file__).resolve().parent

def panels(pack,raw,n):
    s=json.loads((pack/'review/union_square/scene.json').read_bytes())
    rows=list(csv.DictReader((HERE.parents[1]/'twentyfourth/verification/revised.csv').open()))
    ids=[r['uid']for r in rows if r['area']=='union_square' and r['kind']=='historic' and not r['review']]
    index={r['id']:r for r in s['records']}
    a,b,c,d=s['box']
    if n<3:
        ims=[]
        for y in ('1924','1951','1996','2024'):
            layer=s['images'][y]; f=pack/layer['path']
            assert sha256(f.read_bytes()).hexdigest()==layer['sha256']
            ims.append(Image.open(f).convert('RGB'))
        def uv(x,y):
            return (x-a)*ims[0].width/(c-a),(d-y)*ims[0].height/(d-b)
        ids=ids[n*7:n*7+7]
        plate=Image.new('RGB',(1098,200*len(ids)))
        for i,k in enumerate(ids):
            p=index[k]['parts']
            xx,yy=zip(*(xy for part in p for xy in part[0]))
            x,y=uv((max(xx)+min(xx))/2,(max(yy)+min(yy))/2)
            side=ceil(max(28,.84*max(max(xx)-min(xx),max(yy)-min(yy)))*ims[0].width/(c-a))
            box=(round(x)-side,round(y)-side,round(x)+side,round(y)+side)
            ImageDraw.Draw(plate).text((3,i*200+92),k.split('-')[2])
            for col,img in enumerate(ims+[ims[-1]]):
                patch=img.crop(box).resize((198,198))
                if col==4:
                    for part in p:
                        for ring in part:
                            ImageDraw.Draw(patch).line([tuple((v-w)*99/side for v,w in zip(uv(*pt),box))for pt in ring],fill='orange',width=2)
                plate.paste(patch,(98+col*200,i*200))
    else:
        f=Transformer.from_crs(32618,3857,always_xy=True).transform
        targets={'848':(170,244),'845':(16,97),'559':(172,-270),'873':(250,58)}
        plate=Image.new('RGB',(1332,1256))
        for ix,(l,(x,y)) in enumerate(targets.items()):
            x,y=f(x+s['extent'][0]-a,y+s['extent'][1]-b)
            m=20037508.342789244
            i,j=[round((v+m)*2**25/m)for v in (x,-y)]
            ImageDraw.Draw(plate).text((5,ix*314+145),l)
            for col,year in enumerate([2001,2006,2008,2010]):
                patch=Image.new('RGB',(156,156))
                for u in range((i-78)//256,(i+77)//256+1):
                    for w in range((j-78)//256,(j+77)//256+1):
                        tile=Image.open(raw/f'T{year}_{u}_{w}')
                        assert tile.size==(256,256)
                        patch.paste(tile,(u*256-i+78,w*256-j+78))
                plate.paste(patch.resize((312,312)),(76+col*314,ix*314))
    return plate
if __name__=='__main__':
    panels(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3])).save(sys.stdout.buffer,format='JPEG',quality=92)
