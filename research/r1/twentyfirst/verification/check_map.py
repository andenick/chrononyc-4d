"""Fixed all-site image diagnostics. No fitting or automatic coordinate transfer."""
import json
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
from scipy import ndimage, signal
from PIL import Image

HERE=Path(__file__).resolve().parent
SLUGS=('charlotte_st','eastern_pkwy','union_square','astoria_33_31')
pin=lambda p:sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())


def shift(a,east,north):
    return np.roll(a,(-north,east),axis=(0,1))


def energy(a):
    g=ndimage.gaussian_gradient_magnitude(a.astype(float),1.5)
    return np.minimum(g,np.percentile(g,95))


def sums(a,size):
    s=np.pad(a.cumsum(0).cumsum(1),((1,0),(1,0)))
    return s[size:,size:]+s[:-size,:-size]-s[size:,:-size]-s[:-size,size:]


def locate(old,ref,corner=(32,32),side=256):
    x,y=corner
    a=old[y:y+side,x:x+side]
    b=ref[y-32:y+side+32,x-32:x+side+32]
    centered=a-a.mean()
    norm=np.linalg.norm(centered.ravel())
    variance=sums(b*b,side)-sums(b,side)**2/a.size
    cov=signal.fftconvolve(b,centered[::-1,::-1],mode='valid')
    scale=norm*np.sqrt(np.maximum(variance,0))
    ncc=np.divide(cov,scale,out=np.full_like(cov,-np.inf),where=scale>1.e-10)
    if not np.isfinite(ncc).any():
        return dict(offset=None,score=None)
    iy,ix=np.unravel_index(np.argmax(ncc),ncc.shape)
    yy,xx=np.indices(ncc.shape)
    alt=np.max(ncc[np.hypot(xx-ix,yy-iy)>8])
    value=lambda z:round(float(z),6) if np.isfinite(z) else None
    return dict(offset=[int(ix-32),int(32-iy)],zero=value(ncc[32,32]),score=value(ncc[iy,ix]),
                alternative=value(alt),margin=value(ncc[iy,ix]-alt),boundary=bool(ix in (0,64) or iy in (0,64)))


def registration(a,b,spacing):
    hit=locate(a,b)
    hit['reject']=issues=[]
    if hit['offset'] is None:
        issues.append('no_contrast')
        return hit
    hit['east_north_m']=[round(float(v),2) for v in np.multiply(hit['offset'],spacing)]
    if hit['score']<.30:issues.append('low_peak')
    if hit['boundary']:issues.append('boundary')
    if hit['margin'] is None or hit['margin']<.05:issues.append('repetition')
    quadrants={k:locate(a,b,(u,v),128) for k,u,v in [('NW',32,32),('NE',160,32),('SW',32,160),('SE',160,160)]}
    hit['quadrants']=quadrants
    offsets=[q['offset'] for q in quadrants.values() if q['offset'] is not None]
    if len(offsets)<4:
        issues.append('no_quadrant_contrast')
    else:
        dist=max(float(np.linalg.norm(np.subtract(p,q))) for p in offsets for q in offsets)
        hit['spread_samples']=round(dist,4)
        if dist>8:issues.append('quadrant_disagreement')
    return hit


def check_native(scene,src,out,scratch,slug,size=768):
    """Pixel center transfer, independent of gdalwarp. No coordinate refinement."""
    import os, subprocess
    from shapely import wkt
    from shapely.geometry import Polygon
    from pyproj import Transformer
    opts=['-oo','DPI=400'] if src.suffix=='.pdf' else []
    env=dict(os.environ,GDAL_PAM_ENABLED='NO',PROJ_NETWORK='OFF')
    meta=json.loads(subprocess.check_output(['gdalinfo','-json',*opts,str(src)],env=env))
    geo=meta['geoTransform']
    assert geo[2]==geo[4]==0
    dst=meta['coordinateSystem']['wkt']
    transform=Transformer.from_crs(scene['crs'],dst,always_xy=True)
    xmin,ymin,xmax,ymax=scene['extent']
    def projected(ix,iy):
        return transform.transform(xmin+(xmax-xmin)*ix/size,ymax-(ymax-ymin)*iy/size)
    def pixels(x,y):
        return (x-geo[0])/geo[1],(y-geo[3])/geo[5]
    t=np.linspace(0.,size,129)
    z=t*0
    edge=Polygon(zip(*projected(np.r_[t,z+size,size-t,z],np.r_[z,t,z+size,size-t])))
    if opts:
        neatline=wkt.loads(meta['metadata']['']['NEATLINE'])
        model='metadata neatline'
    else:
        tt=Transformer.from_crs(4267,dst,always_xy=True)
        p=np.linspace(0,.25,129)
        q=p*0
        neatline=Polygon(zip(*tt.transform(np.r_[p,q+.25,.25-p,q]-74,np.r_[q,p,q+.25,.25-p]+40.50)))
        model='nominal NAD27 quad, paper NW (~435,293) inspected visually'
    left,bottom,right,top=edge.bounds
    x1,y1=pixels(left,top)
    x2,y2=pixels(right,bottom)
    u,v=int(x1)-5,int(y1)-5
    assert neatline.contains(edge)
    path=scratch/(slug+'-native.png')
    subprocess.run(['gdal_translate','-q','-of','PNG',*opts,'-srcwin',str(u),str(v),str(int(x2)-u+6),
                    str(int(y2)-v+6),str(src),str(path)],env=env,check=True)
    native=np.array(Image.open(path).convert('RGB'),dtype=float)
    img=np.array(Image.open(out).convert('RGBA'),dtype=int)
    assert img.shape==(size,size,4)
    iy,ix=np.mgrid[20:size-20:4,20:size-20:4]
    a,b=pixels(*projected(ix+.5,iy+.5))
    rgb=np.stack([ndimage.map_coordinates(band,[b-v-.5,a-u-.5],order=1)
                  for band in native.transpose(2,0,1)],axis=2)
    rgb=np.floor(rgb+.5).astype(int)
    def stats(test):
        delta=np.abs(rgb-test[:,:,:3])
        return dict(mae=round(float(delta.mean()),6),p95=float(np.percentile(delta,95)),max=int(delta.max()),
                    pixels_over_one=int(np.any(delta>1,axis=2).sum()))
    challenges={str((dx,dy)):stats(img[iy+dy,ix+dx]) for dx,dy in [(0,0),(-20,0),(20,0),(0,20),(0,-20)]}
    challenges['flip_ns']=stats(img[size-1-iy,ix])
    return dict(native_pitch_m=round(geo[1],6),native_bounds_px=np.round([x1,y1,x2,y2],3).tolist(),
                model=model,clearance_m=round(edge.distance(neatline.boundary),2),samples=int(ix.size),
                alpha_incomplete=int(np.sum(img[:,:,3]!=255)),challenges=challenges)


def execute(pack,acquisition,scratch):
    import os
    os.environ['PROJ_NETWORK']='OFF'
    scratch.mkdir(exist_ok=True)
    pins=read(HERE.parent/'maps/pins.json')
    maps=read(acquisition/'a/maps.json')
    assert maps==read(HERE.parent/'maps/a.json')
    results=dict(approved=False,public=False,design=pin(HERE/'design.json'),areas={})
    assert results['design']=='b18e8c04ddb60b19a720921cf74594184c5cb87486c260280bed96dd4ea890f6'
    images={}
    for slug in SLUGS:
        manifest=pack/'review'/slug/'scene.json'
        assert pin(manifest)==pins['scenes'][slug]
        scene=read(manifest)
        data=maps[slug]
        assert not (data['registered'] or scene['public'] or scene['registration_accepted'])
        image=data['early']
        assert image['crs']==scene['crs'] and image['extent']==scene['extent']
        src=acquisition/data['file']
        assert pin(src)==pins['sources'][src.name]['sha256']
        results['areas'][slug]=r=dict(file=src.name,sha256=pin(src),url=pins['sources'][src.name]['url'],
                                     scene=pin(manifest),extent=image['extent'],crs=image['crs'],images={})
        assert scene['images']['1947']['extent']==scene['extent']
        assert scene['images']['1947']['crs']==scene['crs']
        paths={'early':acquisition/'a'/slug/'early.png'}
        for key in ('1947','2024'):
            meta=scene['images'][key]
            paths[key]=pack/meta['path']
            assert pin(paths[key])==meta['sha256']
        assert pin(paths['early'])==image['sha256']
        urls={'CENTRAL':'NY_Central%20Park_122894_1947_24000_geo.tif','BROOKLYN':'NY_Brooklyn_123124_1947_24000_geo.tif'}
        latter=scene['images']['1947']
        r['later_url']='https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF/NY/'+urls[latter['sheet']]
        r['later_source_sha256']=latter['source_sha256']
        r['aerial']='https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Orthos_2024/MapServer'
        r['transfer']=check_native(scene,src,paths['early'],scratch,slug)
        scene_box=np.asarray(scene['box'])
        r['approx_spacing_m']=((scene_box[2:]-scene_box[:2])/320).tolist()
        sheet=Image.new('RGB',(1380,460))
        for i,(key,f) in enumerate(paths.items()):
            im=Image.open(f).convert('RGB')
            r['images'][key]=dict(sha256=pin(f),dimensions=im.size)
            sheet.paste(im.resize((460,460),Image.Resampling.LANCZOS),(460*i,0))
            images[slug,key]=energy(np.asarray(im.convert('L').resize((320,320),Image.Resampling.LANCZOS)))
        sheet.save(scratch/(slug+'.jpg'),quality=94)
    for i,slug in enumerate(SLUGS):
        r=results['areas'][slug]
        other=SLUGS[(i+1)%4]
        r.update(other=other,diagnostics={},controls={})
        for x,y in [('early','1947'),('early','2024'),('1947','2024')]:
            a,b=images[slug,x],images[slug,y]
            def run(left,right):
                return registration(left,right,r['approx_spacing_m'])
            r['diagnostics'][x+'-'+y]=dict(direct=run(a,b),mirror=run(a[::-1],b),other=run(a,images[other,y]))
        for key in ('early','1947','2024'):
            a=images[slug,key]
            r['controls'][key]=[]
            for dx,dy in ((0,0),(12,7),(-9,-11)):
                hit=locate(a,shift(a,dx,dy))
                assert np.max(np.abs(np.subtract(hit['offset'],[dx,dy])))<=1
                r['controls'][key].append(hit)
    return results


if __name__=='__main__':
    print(json.dumps(execute(*map(Path,sys.argv[1:])),indent=2,allow_nan=False))
