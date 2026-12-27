"""Check map addresses and interior gradients. Private diagnostic panels optional."""
import json
import sys
from hashlib import sha256
import numpy as np
import shapely as sh
from pyproj import Transformer
from PIL import Image, ImageDraw
from measure import (S, HERE, OUT, Y, old, current, hits, origin, write, read, mask, r, q, cases, table)


def verify(where, manifest):
    rows={}
    for k,v in manifest.items():
        payload=(where/k).read_bytes()
        assert sha256(payload).hexdigest()==v['sha256']
        rows[k]=json.loads(payload)
    return rows


municipal=verify(OUT,json.loads((HERE/'municipal.json').read_bytes()))
earlier=verify(S/'r1y-queens',{k:v for k,v in json.loads((Y/'receipts.json').read_bytes()).items()
                        if k in ("AP","present")})
project=Transformer.from_crs(4326,32618,always_xy=True).transform
lots={a['bbl']:sh.affinity.translate(sh.transform(sh.geometry.shape(a["the_geom"]),project,interleaved=False),
      -origin[0],-origin[1]) for a in municipal['TAX']}
docs={r['document_id']:r for r in municipal['INDEX0']}
addresses = []
for k in municipal['BASE']:
    if k['document_id'] not in docs:
        continue
    doc=docs[k['document_id']]
    if (k['block']=='591' and doc['doc_type']!='AGMT') or         (k['block']=='649' and doc['doc_type'] not in ('MAPS','CDEC')):
        continue
    addresses.append(dict(block=k['block'],lot=k['lot'],number=k['street_number'],street=k['street_name'],
        type=doc['doc_type'],doc=k['document_id'],dated=doc['document_date'][:10],
        recorded=doc['recorded_datetime'][:10],through=k['good_through_date'][:10]))
write('addresses',addresses)
parcel=[]
for b,p in {**old,**current}.items():
    for lot,g in lots.items():
        area=p.intersection(g).area
        if area<=.01:
            continue
        a=next(j for j in municipal['TAX'] if j['bbl']==lot)
        parcel.append(dict(geometry=b,bbl=lot,effective=a.get('effective_tax_year',''),m2=r(area),
                           fraction=r(area/p.area),
                           ap='|'.join(j['house_number'] for j in earlier['AP'] if j.get('bin')==b),
                           base_bbl=next((j['base_bbl'] for j in earlier['present'] if j['bin']==b),''),
                           accepted=False))
write('parcels',parcel)

medians={}
bands=[]
for code in ['4920','9306']:
    cloud=read(code)
    for a in hits:
        k,b=a['case'],a['bin']
        p=current[b]
        ground=cloud[cloud[:,3]==2]
        g=np.median(ground[mask(ground,p.buffer(8))&~mask(ground,p),2])
        first=cloud[np.isin(cloud[:,3],[1,6])&(cloud[:,4]==1)]
        sub=first[mask(first,p.buffer(-.7))]
        east=np.array([.8578,-.514])
        north=np.array([.514,.8578])
        uv=(sub[:,:2]-np.array(p.centroid.coords[0])) @ np.stack([east,north],axis=1)
        h=sub[:,2]-g
        for axis in (0,1):
            for j in np.unique(np.floor(uv[:,axis]/2).astype(int)):
                take=(uv[:,axis]>=2*j)&(uv[:,axis]<2*j+2)
                low,m,high=q(h[take])
                bands.append(dict(code=code,bin=b,axis=('ESE','NNE')[axis],from_m=2*j,to_m=2*j+2,
                                  n=int(take.sum()),p10=low,median=m,p90=high,accepted=False))
        # Exploratory sensitivity to returns per cell, bypassing strip-density differences.
        target=old[k].intersection(p).buffer(-1)
        observations=first[mask(first,target)]
        grid={}
        for x,y,z in observations[:,:3]:
            grid.setdefault((int(np.floor(x)),int(np.floor(y))),[]).append(z-g)
        medians[(code,b)]={cell:np.median(v) for cell,v in grid.items()}
        if '--panels' not in sys.argv:
            continue
        x,y=old[k].centroid.coords[0]
        im=Image.new('RGB',(320,320),'#0b1026')
        pen=ImageDraw.Draw(im)
        def xy(a,b):
            return (160+8*(a-x),160-8*(b-y))
        for e,n,h in first[:,:3]:
            if abs(e-x)>20 or abs(n-y)>20:
                continue
            i,j=xy(e,n)
            h-=g
            col=['#5f6d8e','#8fe2d5','#138aab','#aeac5d','#d38444','#f24467','#f2b7ee'][int(np.searchsorted([8,11,14,17,20,22],h))]
            pen.rectangle((i-1,j-1,i+1,j+1),fill=col)
        for shape,col in [(old[k],'#ffce55'),(p,'white')]:
            pen.line([xy(*pt) for pt in shape.exterior.coords],fill=col,width=1)
        pen.rectangle((0,0,128,18),fill='black')
        pen.text((3,3),f'{code} / {k} / {b}',fill='white')
        im.save(OUT/f'{code}-{b}.png')
write('bands',bands)
pairs=[]
for a in hits:
    k,b=a['case'],a['bin']
    u,v=medians['4920',b],medians['9306',b]
    shared=sorted(u.keys() & v.keys())
    x,y=[np.array([z[c] for c in shared]) for z in (u,v)]
    historic=float(cases[k]['height_ft'])*.3048
    new=float(a['roof_ft'])*.3048
    prop=(70 if k=='Q12' else 40)*.3048
    pairs.append(dict(case=k,bin=b,occupied14=len(u),occupied17=len(v),paired=len(x),
        med14=r(np.median(x)),med17=r(np.median(y)),med_abs_change=r(np.median(abs(x-y))),
        p90_abs_change=r(np.percentile(abs(x-y),90)),within1m=int((abs(x-y)<1).sum()),
        both_near_old=int(((abs(x-historic)<1)&(abs(y-historic)<1)).sum()),
        both_near_now=int(((abs(x-new)<1)&(abs(y-new)<1)).sum()),
        both_near_proposal=int(((abs(x-prop)<1)&(abs(y-prop)<1)).sum()),
        accepted=False))
write('paired',pairs)
for k in cases:
    page=S/'r1y-queens'/(k.lower()+'.jpg')
    expected=next(t['sha256'] for t in table('panels') if t['case']==k)
    assert sha256(page.read_bytes()).hexdigest()==expected
