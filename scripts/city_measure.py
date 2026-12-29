"""Triage historical scenes, without inferring ground change or accepting registrations."""
from pathlib import Path
import sys,json,itertools,collections
import cv2
import numpy as np
from PIL import Image
from city_sample import private_root,SERVICES,regions,sample_url,inspect_tile
from city_overview import grid

def compare(frames):
    scores={}
    for a,b in itertools.combinations(frames,2):
        x,y=frames[a],frames[b]
        if x is None or y is None:continue
        # Local contrast at block scale, no translation search, no resampling to a best shift.
        def detail(gray):
            v=gray.astype('float32')
            return (cv2.GaussianBlur(v,(0,0),2)-cv2.GaussianBlur(v,(0,0),11))[16:-16,16:-16]
        u,v=detail(x),detail(y)
        if u.std()<1 or v.std()<1:continue
        scores[f'{a}-{b}']=round(float(np.corrcoef(u.ravel(),v.ravel())[0,1]),3)
    return scores


def read(root,keys,level):
    refs={}
    for r in map(json.loads,(root/'samples.jsonl').read_text().splitlines()):
        y,i,j=r['year'],r['x'],r['y']
        if (y,i,j) in refs or r['url']!=sample_url(y,i,j,level):
            raise ValueError('Duplicate or mismatched tile address')
        refs[y,i,j]=r
    if set(refs)!={(y,i,j) for i,j in keys for y in SERVICES}:
        raise ValueError('Manifest does not cover the intended grid exactly')
    for x,y in keys:
        imgs={}
        years={}
        for year in SERVICES:
            r=refs[year,x,y].copy()
            if 'sha256' in r:
                path=root/f'{year}-{x}-{y}.tile'
                data=path.read_bytes()
                if any(r[k]!=v for k,v in inspect_tile(data).items()):
                    raise ValueError('Recheck source tile '+path.name)
                with Image.open(path) as src:
                    lum=np.asarray(src.convert('L'))
                    mask=np.asarray(src.convert('RGBA'))[:,:,3]>0
                    r['opaque']=round(float(mask.mean()),5)
                    if r['quality']=='unchecked':
                        imgs[year]=lum
                        r['edges']=round(float((cv2.Canny(cv2.GaussianBlur(lum,(5,5),1),30,90)>0).mean()),4)
            years[str(year)]=r
        yield dict(x=x,y=y,level=level,years=years,similarity=compare(imgs))


def measure(z):
    data=(z/'nta.geojson').read_bytes()
    areas=regions(data)
    shots=list(read(z,[(a['x'],a['y']) for a in areas],16))
    wide=list(read(z/'overview',list(grid(data)),13))
    for a,r in zip(areas,shots):
        if a['x']!=r['x'] or a['y']!=r['y']:
            raise ValueError('Wrong tile for '+a['code'])
        r.update({k:v for k,v in a.items() if k!='outline'})
    for label,rows in [('local',shots),('city',wide)]:
        info=[record for row in rows for record in row['years'].values()]
        print(label,len(rows),collections.Counter(k['quality'] for k in info),
              len({k.get('sha256') for k in info if 'sha256' in k}),sum(len(k['similarity']) for k in rows))
        (z/(label+'.json')).write_text(json.dumps(rows,ensure_ascii=False))
    return shots,wide


if __name__=='__main__':
    measure(private_root(Path(sys.argv[1])))
