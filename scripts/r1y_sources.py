"""Project R1Y screenshots directly into SHA-pinned OTI z18 originals, without app rasters."""
from pathlib import Path
import csv,sys
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import map_coordinates
from r1y_cases import HERE,read,pin

YEARS=(1924,1951,1996,2024)
SHIFTS=[(0,0),(20,0),(-20,0),(0,20),(0,-20)]


def checked(path,sha,mode="L"):
    if pin(path)!=sha:raise ValueError(f'Digest mismatch {path.name}')
    return np.asarray(Image.open(path).convert(mode))


def sample_factory(scene,folder,log,color=False):
    slug=scene['slug']
    i,j,k,l=log['areas'][slug]['xyz18_inclusive']
    mosaic=np.empty((4,256*(l-j+1),256*(k-i+1)) + ((3,) if color else ()),np.uint8)
    entries={(r['year'],r['x'],r['y']):r for r in log['tiles']}
    for m,year in enumerate(YEARS):
        for x in range(i,k+1):
            for y in range(j,l+1):
                rec=entries[year,x,y]
                if rec['path']!=f'{year}/{x}_{y}.tile':raise ValueError('Tile name')
                raw=checked(folder/rec['path'],rec['sha256'],'RGB' if color else 'L')
                if raw.shape[:2]!=(256,256):raise ValueError('Tile dimensions')
                a,b=(y-j)*256,(x-i)*256
                mosaic[m,a:a+256,b:b+256]=raw
    w,s,e,n=scene['box']
    W,S,E,N=scene['extent']
    project=Transformer.from_crs(scene['crs'],3857,always_xy=True)
    scale=2**25/(6378137*np.pi)
    def samples(x,y):
        u,v=project.transform(W+(x-w)*(E-W)/(e-w),S+(y-s)*(N-S)/(n-s),errcheck=True)
        col=(2**25-256*i-.5)+u*scale
        row=(2**25-256*j-.5)-v*scale
        if min(col.min(),row.min(),mosaic.shape[2]-1-col.max(),mosaic.shape[1]-1-row.max())<0:
            raise ValueError('Outside source')
        if color:
            return np.array([np.dstack([map_coordinates(ch,(row,col),order=1)
                                for ch in im.transpose(2,0,1)]) for im in mosaic])
        return np.array([map_coordinates(im,(row,col),order=1,output=np.float64) for im in mosaic])
    return samples


def require(m):
    if not (m['kept']>=.65 and 1.000001>=m['center']>max(.75,m['shift'],m['wrong'])):
        raise ValueError(str(m))


def test(pack,tiles,frames,out):
    log=read(HERE.parent/'second/tiles/receipts.json')
    specs=read(HERE/'intersections.json')
    report=read(frames/'report.json')
    if report['errors'] or report['index']!=pin(pack/'index.html') or set(report['items'])!=set(specs):
        raise ValueError('Report mismatch')
    rows=[]
    for slug in read(HERE/'design.json')['freeze']:
        path=pack/'review'/slug/'scene.json'
        scene=read(path)
        sample=sample_factory(scene,tiles,log)
        for uid,r in specs.items():
            if slug!=r['area']:continue
            if r['scene']!=pin(path):raise ValueError('Scene drift')
            fs=report['items'][uid]['files']
            order=['clean','held']+(['current'] if r['overlaps'] else [])
            alt=None
            if report['stage']=='z' and len(r['overlaps'])>1 and r['overlaps'][1]['share']>=.1:
                alt=r['overlaps'][1]['id']
                order.append('alternate')
            if set(fs)!=set(order):raise ValueError('Mode')
            west,south,east,north=r['extent']
            def screen(file):
                return checked(frames/file,report['frames'][file]).astype(float)
            captures={mode:screen(fs[mode]['file']) for mode in order}
            for p,year in enumerate(YEARS):
                panel=fs['clean']['panels'][p]
                left,top,w,h=(round(panel[key]) for key in ('left','top','width','height'))
                yy,xx=np.mgrid[26:h-26:3,26:w-26:3]
                valid=(xx>=76)|(yy>=46)
                xx,yy=xx[valid],yy[valid]
                refs=[sample(west+(xx+.5+dx)*(east-west)/w,north-(yy+.5+dy)*(north-south)/h) for dx,dy in SHIFTS]
                clean=captures['clean'][yy+top,xx+left]
                for mode in order:
                    frame=fs[mode]['panels'][p]['frame']
                    target=dict(clean=None,held=uid,alternate=alt,current=r['overlaps'][0]['id'] if r['overlaps'] else None)
                    if (uid,year,target[mode])!=(frame['id'],frame['year'],frame['trace']):raise ValueError('Frame key')
                    actual=captures[mode][yy+top,xx+left]
                    keep=abs(actual-clean)<=12
                    compare=[actual,refs[0][p],*[a[p] for a in refs[1:]],*np.delete(refs[0],p,axis=0)]
                    score=np.corrcoef(np.array(compare)[:,keep])[0,1:]
                    m=dict(area=slug,uid=uid,year=year,layer=mode,kept=round(float(keep.mean()),6),
                           center=round(float(score[0]),6),shift=round(float(score[1:5].max()),6),
                           wrong=round(float(score[5:].max()),6))
                    require(m)
                    rows.append(m)
    if len(rows)!=(496 if report['stage']=='z' else 484):raise ValueError(len(rows))
    with out.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),min(r['kept'] for r in rows),min(r['center'] for r in rows),
          min(r['center']-r['shift'] for r in rows),min(r['center']-r['wrong'] for r in rows))


if __name__=='__main__':
    test(*map(Path,sys.argv[1:]))
