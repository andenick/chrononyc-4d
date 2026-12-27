"""Independent scene-to-image locator expectations. Reads only R1N C and original USGS TIFFs."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import union_all
from shapely.geometry import Polygon, LineString

HERE=Path(__file__).resolve().parent
CACHE=Path(sys.argv[1])
PACK=CACHE/'r1n/c/pack'
read=lambda f: json.loads(f.read_bytes())
sha=lambda f: sha256(f.read_bytes()).hexdigest()
design=read(HERE/'reservation.json')
sources=read(HERE/'../../fourteenth/change/sources.json')['layers']
usgs={r['key']:r for r in read(HERE/'../../archives/receipts.json')}


def scores(rows):
    # Difference from nearest flanking lines three pixels away.
    return ((rows[3:-3].astype(float)-0.5*(rows[:-6].astype(float)+rows[6:]))>20).sum(axis=1)


def native(key,extent):
    p=CACHE/'r1-archives'/key
    record=usgs[key]
    assert sha(p)==record['sha256']
    res=dict(url=record['url'],sha256=record['sha256'],photo=record['aerial_year'],roads=record['road_year'])
    with Image.open(p) as im:
        assert im.tag_v2[322]==im.tag_v2[323]==512
        gray=np.asarray(im.convert('L'))
        u,v=im.tag_v2[33922][3:5]
        step=im.tag_v2[33550][0]
    tr=Transformer.from_crs(3857,'+proj=tmerc +lat_0={} +lon_0={} +datum=NAD27'.format(
        record['lat_0'],record['lon_0']),always_xy=True)
    a,b,c,d=extent

    def source(x,y):
        X,Y=tr.transform(a+x/768*(c-a),d-y/768*(d-b))
        return [(X-u)/step,(v-Y)/step]

    x,y=map(round,source(0,0))
    e,h=map(round,source(768,768))
    window=gray[y:h,x:e]
    res['approximate_scan_bounds']=[x,y,e,h]
    for name,raster,data,off in [('row',gray,window,y),('column',gray.T,window.T,x)]:
        lines=range(511,len(raster)-4,512)
        def fraction(i):
            line=raster[i].astype(float)
            diff=line-0.5*(raster[i-3].astype(float)+raster[i+3])
            return round(float((diff>20).mean()),4)
        # Use block-center rows as an internal comparison group.
        contrast=[fraction(i) for i in lines]
        middle=[fraction(i-256) for i in lines]
        test=scores(data)
        peak=test.argmax()
        res[name]=dict(peak=int(peak)+3+off,n=int(test[peak]),span=data.shape[1],
                       over_40pct_at_tile_end=sum(i>.40 for i in contrast),
                       over_40pct_at_tile_center=sum(i>.40 for i in middle),total=len(contrast))
    return res


def inspect(slug):
    p=PACK/'review'/slug/'scene.json'
    s=read(p)
    assert not s['registration_accepted'] and not s['public']
    x,y,e,h=s['box']
    geom={r['id']:union_all([Polygon(z[0],z[1:]) for z in r['parts']]) for r in s['records']}
    q=design[slug]
    look=[q['anchor'],*q['challenge']]
    ids={b:next(r['id'] for r in s['records'] if r.get('bin')==b) for b in look}
    mask=union_all([Polygon(r) for r in s['masks']['1924']['rings']])
    hits=[k for k,g in geom.items() if g.intersection(mask).area>0]
    assert set(hits)==set(s['masks']['1924']['affected'])
    result=dict(scene=sha(p),mask_1924_hits=sorted(hits),locators={},layers={})
    for b,k in ids.items():
        g=geom[k]
        a=g.representative_point()
        assert g.contains(a)
        result['locators'][b]=dict(id=k,point=[round(a.x,4),round(a.y,4)],
            point_masked=mask.covers(a),mask_m2=round(g.intersection(mask).area,3),
            fraction=round(g.intersection(mask).area/g.area,6))
    for yr in design['years']:
        rec=s['images'][yr]
        src=PACK/rec['path']
        assert sha(src)==rec['sha256']
        with Image.open(src) as im:
            w,t=im.size
            img=np.asarray(im.convert('L'))
        layer=dict(image_sha256=sha(src),size=[w,t],xy={})
        for b,detail in result['locators'].items():
            u,v=detail['point']
            layer['xy'][b]=[round((u-x)*w/(e-x),2),round((h-v)*t/(h-y),2)]
        if yr=='1947':
            assert [w,t]==[768,768]
            layer['sheet']=native(rec['sheet'],rec['extent'])
            assert layer['sheet']['sha256']==rec['source_sha256']
            for typ,m in [('row',img),('column',img.T)]:
                counts=scores(m)
                peak=int(counts.argmax())+3
                item=dict(index=peak,n=int(counts.max()),span=m.shape[1])
                if slug=='eastern_pkwy':
                    a=x+(peak+.5)*(e-x)/w
                    b=h-(peak+.5)*(h-y)/t
                    line=LineString([(x,b),(e,b)] if typ=='row' else [(a,y),(a,h)])
                    item['crosses']=[k for k,g in geom.items() if line.intersects(g)]
                layer[typ]=item
        else:
            layer['item']=sources[yr]['item']
            layer['url']=sources[yr]['url']
        result['layers'][yr]=layer
    return result


if __name__=='__main__':
    print(json.dumps({slug:inspect(slug) for slug in ('charlotte_st','eastern_pkwy')},indent=2))
