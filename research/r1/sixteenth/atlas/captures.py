"""Independent pinhole reconstruction and sparse ray checks of actual GPU captures."""
import PIL.Image as Image
from screen import *

CODES = {NE:16231254, SE:5232078, BANK:16231254}


def pixels(path):
    data = np.asarray(Image.open(path).convert('RGB'),np.int32)
    return data[:,:,0]*65536+data[:,:,1]*256+data[:,:,2]


def rays(f):
    y,x = np.mgrid[1:480:4,1:720:4]
    eye = np.array(f['eye'],float)
    dx,dy = x+.5-360,240-y-.5
    view = np.asarray(f['target'])-eye
    view /= np.linalg.norm(view)
    right = np.cross(view,f['up'])
    right /= np.linalg.norm(right)
    up = np.cross(right,view)
    offset = dx[...,None]*right+dy[...,None]*up
    if f['width']:
        return (y,x),eye+offset*f['width']/720,np.broadcast_to(view,offset.shape)
    return (y,x),np.broadcast_to(eye,offset.shape),view+offset*np.tan(np.deg2rad(27.5))/360


def hits(f, records):
    ys, o, d = rays(f)
    depth = np.full(o.shape[:2], np.inf)
    code = np.zeros_like(depth,dtype=np.int32)
    for bid, r in records.items():
        ring, = r['parts'][0]
        poly = sh.Polygon(ring)
        def hit(t,inside):
            ok = (t>.1)&(t<2000)&(t<depth)&inside
            code[ok] = CODES[bid]
            depth[ok] = t[ok]
        for z in [0,r['height']]:
            t = np.divide(z-o[:,:,2], d[:,:,2], out=np.zeros_like(depth), where=d[:,:,2]!=0)
            hit(t,sh.contains_xy(poly,o[:,:,0]+t*d[:,:,0],o[:,:,1]+t*d[:,:,1]))
        for a,b in zip(ring,ring[1:]):
            dx,dy = np.subtract(b,a)
            den = d[:,:,0]*dy - d[:,:,1]*dx
            t = np.divide((a[0]-o[:,:,0])*dy-(a[1]-o[:,:,1])*dx,den,
                          out=np.zeros_like(depth),where=den!=0)
            position = ((o[:,:,0]+d[:,:,0]*t-a[0])*dx+(o[:,:,1]+d[:,:,1]*t-a[1])*dy)/(dx**2+dy**2)
            z = o[:,:,2]+t*d[:,:,2]
            hit(t,(position>=0)&(position<=1)&(z>=0)&(z<=r['height']))
    return ys,code,depth


def compare(base, prior, file, scene):
    f = read(file)
    key = file.stem
    selected = [r for r in scene['records'] if r.get('bin') in CODES and r.get('kind')=='building']
    records = {r['bin']:r for r in selected if r['bin']!=BANK or f['date'][:4]>'1955'}
    assert {r['bin']:r['code'] for r in f['rows']} == {b:CODES[b] for b in records}
    for mode in ['depth','id','color']:
        path = file.with_name(key+'-'+mode+'.png')
        assert digest(path)==f['sha256'][mode]
    ids = pixels(file.with_name(key+'-id.png'))
    dep = pixels(file.with_name(key+'-depth.png'))
    yx,code,depth = hits(f,records)
    good = (ids[yx]==code)&(code>0)
    err = np.abs(dep[yx][good]-depth[good]*1000)
    old = prior/'frames'/file.name
    if old.is_file():
        for mode in ['depth','id','color']:
            assert digest(old.with_name(key+'-'+mode+'.png')) == read(old)['sha256'][mode]
    dis = np.where(ids[yx]!=code)
    offedge = 0
    for i,j in zip(*dis):
        y,x = yx[0][i,j],yx[1][i,j]
        offedge += int(code[i,j] not in ids[y-1:y+2,x-1:x+2])
    stats = dict(away_from_boundary=offedge,rows=f['rows'],pixels=f['pixels'],border=f['border'],a_same=read(old)['sha256']==f['sha256'] if old.is_file() else None,
                 different=int(np.sum(ids[yx]!=code)),matched_foreground=len(err),
                 max_mm=round(float(np.max(err,initial=0)),3),over2mm=int(np.sum(err>2)))
    assert stats['different']<=6
    if f['width'] or f['key'] in ('eye45','eye225'):
        center = np.add(f['target'][:2],np.subtract(scene['extent'][:2],scene['box'][:2]))
        ll = INV.transform(*center)
        dest = INV.transform(*(center+np.subtract(f['eye'][:2],f['target'][:2])))
        if f['width']:
            dest = INV.transform(*(center+[0,f['width']/3]))
            vertices = np.vstack([r['parts'][0][0] for r in selected])
            v = vertices[:,1]-f['target'][1]
            stats['north_south_margin_m'] = short([f['width']/3-v.max(),f['width']/3+v.min()])
        else:
            stats['inside'] = [r['bin'] for r in scene['records'] if r['kind']=='building'
                                and any(sh.Polygon(p[0],p[1:]).covers(sh.Point(f['eye'][:2])) for p in r['parts'])]
        az,_,distance = G.inv(*ll,*dest)
        stats['azimuth_radius'] = short([az%360,distance])
    return stats


def review(baseline,a,b):
    items, crops = {}, {}
    for slug,shortname in [(Q,'qn'),(M,'mn')]:
        scene = read(baseline/'review'/slug/'scene.json')
        for file in sorted((b/'frames').glob(shortname+'-*.json')):
            items[file.stem] = compare(b,a,file,scene)
        plan = read(b/'frames'/(shortname+'-2024-07-01-plan.json'))
        u,v,z = plan['target']
        span = plan['width']
        x0,y0,x1,y1 = scene['box']
        for path in sorted(b.glob(shortname+'-????.png')):
            source = baseline/'review'/slug/(path.stem[-4:]+'.webp')
            im = Image.open(source).convert('L')
            w,h = im.size
            evidence = Image.open(path).convert('L')
            left = (u-span/2-x0)/(x1-x0)*w
            top = (y1-v-span/3)/(y1-y0)*h
            extent = (left,top,left+span*w/(x1-x0),top+span*2/3*h/(y1-y0))
            raw = np.asarray(im.transform(evidence.size,Image.Transform.EXTENT,extent,Image.Resampling.BILINEAR),float)
            actual = np.asarray(evidence,float)
            crops[path.name] = dict(raw=digest(source),image=digest(path),trace=digest(path.with_name(path.stem+'-trace.png')),
                                    gray_mae=short([np.abs(actual-m).mean() for m in (raw,raw[::-1,:],raw[:,::-1])]))
    return dict(crops=crops,launcher=digest(b/'pack/index.html'),frames=items,eligible_for_acceptance=False)


if __name__=='__main__':
    d = review(*map(Path,sys.argv[1:4]))
    if '--print' in sys.argv:
        print(json.dumps(d,indent=2))
    else:
        assert d==read(HERE/'review.json')
        print('Independent R1P B ray checks replayed.')
