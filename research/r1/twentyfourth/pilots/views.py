"""Private diagnostic sheets only. No fit. Columns 1924, 1951, 1996, 2024, keyed 2024."""
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
import json,sys
from math import ceil

def inspect(root,out):
    index={}
    for slug in ('charlotte_st','eastern_pkwy','separate_3029669'):
        s=json.loads((root/'review'/slug/'scene.json').read_bytes())
        ims=[]
        for y in ('1924','1951','1996','2024'):
            layer=s['images'][y]
            src=root/layer['path']
            assert sha256(src.read_bytes()).hexdigest()==layer['sha256']
            ims.append(Image.open(src).convert('RGB'))
        assert all(i.size==ims[0].size for i in ims)
        for r in s['records']:
            if r.get('bin'):index[r['bin']]=r,ims,s['box']
        for r in s.get('inventory',{}).get('other',[]):
            if r['id'].endswith(('_2127864','_3024687')):
                index[r['id'].split('_')[-1]]=dict(parts=[r['paths']]),ims,s['box']
    garages=[r['bin'] for r in json.loads(Path(__file__).with_name('garages.json').read_bytes()) if r['bin'] in index]
    cases='2010278 2088011 2117970 2088309 2010295 2010296 2010302 2113511 3388742 3388743 3029628 3029669 3423681 2126638 2124572 2124436 3395389 3349056 2010271 2010272 3029639'.split()+garages+['3024687']
    for k in range(0,len(cases),8):
        plate=Image.new('RGB',(5*172+82,172*min(8,len(cases)-k)))
        for j,b in enumerate(cases[k:k+8]):
            r,ims,(x0,y0,x1,y1)=index[b]
            def mapxy(x,y):return ((x-x0)*ims[0].width/(x1-x0),(y1-y)*ims[0].height/(y1-y0))
            xs,ys=zip(*(xy for p in r['parts'] for xy in p[0]))
            a,c,d,e=min(xs),min(ys),max(xs),max(ys)
            x,y=mapxy((a+d)/2,(c+e)/2)
            half=ceil(max(18,.85*max(d-a,e-c))*ims[0].width/(x1-x0))
            box=(round(x)-half,round(y)-half,round(x)+half,round(y)+half)
            ImageDraw.Draw(plate).text((5,j*172+75),b)
            for col,source in enumerate(ims+[ims[-1]]):
                tile=source.crop(box).resize((170,170))
                if col==4:
                    for part in r['parts']:
                        for ring in part:
                            ImageDraw.Draw(tile).line([tuple((z-q)*85/half for z,q in zip(mapxy(*pt),box)) for pt in ring],fill='#ffac44',width=2)
                plate.paste(tile,(82+col*172,j*172))
        plate.save(out/f'cases{k//8}.jpg',quality=92)
if __name__=='__main__':
    inspect(Path(sys.argv[1]),Path(sys.argv[2]))
