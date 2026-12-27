"""Project fixed source coordinates through the measured production pilot draw and DEM."""
import csv,sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from r1y_cases import pin,read

YEARS=(1924,1951,1996,2024)


def height(full,path,low,high,u,v):
    im=np.asarray(Image.open(full/path),float)
    packed=im[:,:,0]*256+im[:,:,1]
    h,w=packed.shape
    y,x=v*h-.5,u*w-.5
    return low+(high-low)*map_coordinates(packed,(y,x),order=1,mode='nearest')/65535


def project(full,area,e):
    g=e['ground']
    data=read(full/'terrain'/area/'terrain_meta.json')
    box=data['enu_rect']
    t=np.linspace(0,1,97)
    u,v=np.meshgrid(t,t)
    dem=height(full,data['dem_url'],data['dem_min_rel_m'],data['dem_max_rel_m'],u,v)
    delta=0
    if g['uDeltaMix']:
        layer,=[r for r in data['deltas'] if r['edtf_start']<=e['year']<=r['edtf_end']]
        delta=height(full,layer['url'],g['uDeltaMin'],g['uDeltaMax'],u,v)
    z=(dem*.14+delta)*g['uTerrainExag']
    # The 96x96 plane uses the diagonal from bottom-left to top-right.
    grid=np.arange(24.5,1000,2)/1024
    u,v=np.meshgrid(grid,grid)
    i,j=(u*96).astype(int),(v*96).astype(int)
    a,b=u*96-i,v*96-j
    near,far,right,down=z[j,i],z[j+1,i+1],z[j,i+1],z[j+1,i]
    y=np.where(a+b>1,far*(a+b-1)+right*(1-b)+down*(1-a),near*(1-a-b)+right*a+down*b)
    x=(u-.5)*(box['east_m']-box['west_m'])
    z=(v-.5)*(box['north_m']-box['south_m'])
    points=np.stack([x,y,z,np.ones_like(x)]).reshape(4,-1)
    for name in ('modelMatrix','viewMatrix','projectionMatrix'):
        points=np.array(g[name]).reshape(4,4).T@points
    X,Y,Z,W=points
    with np.errstate(divide='ignore'):
        col=e['left']+(.5+.5*X/W)*e['width']-.5
        row=e['top']+(.5-.5*Y/W)*e['height']-.5
    # Fixed interior, including obstructions. No improvement by manual mask or fit.
    keep=(W>0)&(col>e['left']+16)&(col<e['left']+e['width']-16)&(row>e['top']+178)&(row<e['top']+e['height']-131)
    return u.ravel()[keep],v.ravel()[keep],row[keep],col[keep]


def run(full,frames,out):
    report=read(frames/'report.json')
    assert not report['errors'] and report['index']==pin(full/'index.html')
    scores=[]
    cache={}
    for name,e in report['events'].items():
        shot=frames/(name+'.jpg')
        assert e['sha256']==pin(shot)
        if not e['image'] or name.endswith('-repeat'):continue
        area='eastern_pkwy' if name.startswith('BK') else 'charlotte_st'
        layers=read(full/'maps'/area/'maps_manifest.json')['layers']
        u,v,row,col=project(full,area,e)
        actual=map_coordinates(np.asarray(Image.open(shot).convert('L'),float),(row,col),order=1)
        kept=1.
        if report['stage']=='paired':
            def use(tag):
                p=frames/(name+tag+'.jpg')
                r=report['events'][name+tag]
                assert pin(p)==r['sha256'] and r['year']==e['year']
                if tag=='-repeat':assert r['ground']==e['ground'] and r['image']==e['image']
                else:assert not r['ground']
                return map_coordinates(np.asarray(Image.open(p).convert('L'),float),(row,col),order=1)
            mask=(abs(actual-use('-blank'))>12)&(abs(actual-use('-repeat'))<=5)
            kept=float(mask.mean())
            u,v,actual=u[mask],v[mask],actual[mask]
        def source(year,dx=0,dy=0,flip=False):
            path=full/'orthos'/f'{area}_{year}.png'
            if path not in cache:cache[path]=np.asarray(Image.open(path).convert('L'),float)
            im=cache[path]
            mat=next(l for l in layers if l['year']==year).get('registration')
            x,y=u*1024-.5+dx,(1-v if flip else v)*1024-.5+dy
            if mat and name!='fallback':
                x,y=np.array(mat['inverse_affine_px'])@np.stack([x,y,np.ones_like(x)])
            return map_coordinates(im,((y+.5)*im.shape[0]/1024-.5,(x+.5)*im.shape[1]/1024-.5),order=1,mode='nearest')
        key=e['image']
        if report['stage'] in ('lens','both'):
            pos=e['ground']['uSwipePos']
            assert pos==.5 and bool(e['ground']['uLoupeMode'])==(name=='loupe')
            d=np.hypot(u-pos,v-.5)-.19 if name=='loupe' else pos-u
            for region,side,year in [('primary',d>.012,1951),('comparison',d<-.012,2024)]:
                rasters=[actual,source(year),source(year,flip=True)]
                rasters.extend(source(year,x,y) for x,y in ((20,0),(-20,0),(0,20),(0,-20)))
                rasters.extend(source(k) for k in YEARS if k!=year)
                c=np.corrcoef(np.asarray(rasters)[:,side])[0,1:]
                item=dict(frame=name+'-'+region,year=e['year'],image=year,n=int(side.sum()),fixed=round(c[0],5),
                          flip=round(c[1],5),shift=round(max(c[2:6]),5),wrong=round(max(c[6:]),5),
                          passed=bool(c[0]>max(c[1:]) and side.sum()>100))
                scores.append(item)
                print(item)
            continue
        def expected(year=key,**kw):
            a=source(year,**kw)
            if name in ('split','loupe'):
                b=source(key if year==2024 else 2024,**kw)
                pos=e['ground']['uSwipePos']
                return np.where(u>=pos if name=='split' else np.hypot(u-pos,v-.5)<=.19,b,a)
            return a
        alternatives=[expected(year=y) for y in YEARS if y!=key]
        controls=[expected(dx=a,dy=b) for a,b in ((20,0),(-20,0),(0,20),(0,-20))]
        values=np.corrcoef([actual,expected(),expected(flip=True),*controls,*alternatives])[0,1:]
        ok=values[0]>max(values[1:]) and len(actual)>100
        result=dict(frame=name,year=e['year'],image=key,n=len(actual),fixed=round(values[0],5),
                    flip=round(values[1],5),shift=round(max(values[2:6]),5),wrong=round(max(values[6:]),5),passed=bool(ok))
        if report['stage']=='paired':
            result.update(kept=round(kept,5),passed=bool(ok and kept>=.25))
        print(*result.values(),flush=True)
        scores.append(result)
    with out.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(scores[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(scores)
    if not all(r['passed'] for r in scores):raise SystemExit(1)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
