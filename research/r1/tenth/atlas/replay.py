"""Replay private historical checks against cached sources. No network calls or exports."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

import laspy
import numpy as np
from pyproj import Transformer
from shapely import Polygon

HERE=Path(__file__).resolve().parent
CACHE=Path(sys.argv[1])
BASE=HERE.parents[2]/'expansion'
receipts={r['id']:r for r in json.loads((HERE/'receipts.json').read_text())}
fixed=json.loads((HERE/'freeze.json').read_text())
forward=Transformer.from_crs(4326,32618,always_xy=True)
backward=Transformer.from_crs(32618,4326,always_xy=True)


def path(key):
    item=receipts[key]
    root=CACHE.parent/item['reuse'] if 'reuse' in item else CACHE
    p=root/key
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],key
    return p


def records(key):
    return json.loads(path(key).read_bytes())


def survey(layer,center):
    rows=[]
    for key,item in receipts.items():
        if not key.startswith('L'+layer+'_'):
            continue
        d=laspy.read(path(key))
        assert len(d.points)==item['count']
        p=np.column_stack((d.x,d.y,d.z,d.classification,d.return_number,d.withheld))
        p[:,:2]-=center
        rows.append(p[(abs(p[:,:2])<15).all(axis=1)&(p[:,5]==0)&(p[:,2]>-3)&(p[:,2]<70)])
    p=np.concatenate(rows)
    r=np.linalg.norm(p[:,:2],axis=1)
    g=p[(p[:,3]==2)&(r>4)&(r<10),2]
    p[:,2]-=np.median(g)
    first=p[(p[:,3]==1)&(p[:,4]==1)]
    angle=np.radians(fixed['grid_angle_degrees'])
    basis=np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
    tails=[]
    for shift in [0,-6,6]:
        q=first[np.linalg.norm(first[:,:2]-[shift,0],axis=1)<fixed['search_radius_m']]
        tails.append(dict(east=shift,n=len(q),above5=int(sum(q[:,2]>5)),peak=round(float(max(q[:,2])),3)))
        if shift==0:
            target=q
    bands={}
    for key in ('pedestal_band_m','upper_band_m'):
        lo,hi=fixed[key]
        q=target[(target[:,2]>lo)&(target[:,2]<hi)]
        parts=q[:,:2]@basis
        _,axes=np.linalg.eigh(np.cov(q[:,:2].T))
        angle=np.degrees(np.arctan2(*axes[:,1]))%180
        err=np.linalg.norm(np.maximum(abs(parts)-[1.1811,2.286],0),axis=1)
        inside=(abs(parts)<=fixed['proxy_half_width_length_m']).all(axis=1)
        row=dict(n=len(q),axis=round(float(angle),3),mean_xy=np.mean(q[:,:2],axis=0).round(4).tolist(),
                 projected_span=np.ptp(parts,axis=0).round(4).tolist(),
                 min_median_max=np.percentile(q[:,2],[0,50,100]).round(4).tolist(),
                 upper_box_hits=int(sum(err==0)),lower_box_hits=int(sum(inside)),
                 median_max_overrun=np.percentile(err,[50,100]).round(4).tolist())
        if key=='pedestal_band_m':
            row['median_abs_top_delta']=round(float(np.median(abs(q[:,2]-3.9624))),4)
        bands[key]=row
    return dict(layer=layer,n=len(target),ground_n=len(g),ground_q10_median_q90=np.percentile(
        g,[10,50,90]).round(4).tolist(),controls=tails,bands=bands)


def directories():
    pattern=re.compile(r'(?<!\d)(?:(?:33[ .–—-]?0[12]|32[ .–—-]?1[78])[, .]+31(?:st)?\s*(?:av|a[uv]|ave)|(?:31[ .–—-]?0[457]|30[ .–—-]?9[458])[, .]+33(?:rd|d)?(?!\d))',re.I)
    for key,total in [('T24',0),('DIR26.txt',0),('T27',1),('T27B',1),('DIR28.txt',1)]:
        with path(key).open() as file:
            assert sum(bool(pattern.search(line)) for line in file)==total,key
    output=[]
    for k in ('D27','ASTORIA','DIR28'):
        m=records(k)['metadata']
        assert 'by/4.0' in m['licenseurl'] and 'access-restricted-item' not in m
        text=gzip.decompress(path(k+'searchtext').read_bytes()).decode()
        pageindex=json.loads(gzip.decompress(path(k+'pageindex').read_bytes()))
        assert len(text)==pageindex[-1][1]
        hits=list(re.finditer(r'31[- ]0[45] 33d',text))
        assert len(hits)==1
        hit=hits[0]
        i,info=next((i,p) for i,p in enumerate(pageindex) if p[0]<=hit.start()<p[1])
        assert receipts[k+'hocr']['headers']['Range']==f'bytes={info[2]}-{info[3]-1}'
        assert '/page/n'+str(i)+'/' in receipts[k+'scan']['url']
        xml=path(k+'hocr').read_text()
        words=re.findall(r'x_wconf (\d+);[^>]+>([^<]+)</span>',xml)
        j=next(n for n,t in enumerate(words) if t[1]==hit[0][:5] and words[n+1][1].startswith('33d'))
        output.append(dict(key=k,page=i,edition=m['volume'],ocr=hit[0],offset=hit.start(),
                           confidence=[int(words[n][0]) for n in (j,j+1)],address_only=True))
    return output


def corners():
    assert {r['acct_id']:r['bin'] for r in records('FIRE')}=={
        '443880':'4008898','444008':'4009053'}
    assert records('STOREQ')==records('STOREQ2')
    storefronts=records('STOREQ')
    assert sum(r.get('property_street_address_or')=='33 31 AVENUE' for r in storefronts)==6
    assert any('41ST' in r.get('property_street_address_or','') and
               r['property_street']=='31 AVENUE' for r in storefronts)
    assert not records('HISTQ')
    assert sum('AKA 30-95' in r.get('additionaladdressinformation','')
               and r.get('actualaddressofpremises')=='33-01 31ST AVE'
               for r in records('PERM'))==1
    scene=json.loads((BASE/'astoria_33_31.json').read_text())
    origin=forward.transform(*scene['center'])
    result=[]
    for b in ['4008898','4009053','4008438','4430932','4430931']:
        feature,=[f for f in scene['features'] if f.get('bin')==b]
        p=Polygon(feature['geom'][0],feature['geom'][1:])
        xy=np.asarray(p.centroid.coords[0])
        assert p.contains(p.centroid)
        hits={}
        for r in sorted(records('DCWP'),key=lambda row:row['insp_dt']):
            if r['bin']==b:
                assert r['bbl']==feature['bbl']
                label=r['bldg_nbr']+' '+r['street']
                info=hits.setdefault(label,dict(first=r['insp_dt'][:10],id=r['rec_id'],n=0))
                info['n']+=1
        result.append(dict(bin=b,bbl=feature['bbl'],lot_year=feature['built'],xy=xy.round(4).tolist(),
                           lonlat=np.round(backward.transform(*(origin+xy)),9).tolist(),dcwp=hits,
                           hpd=[f['buildingid'] for f in records('HPDQ') if f['bin']==b],entrance=None))
    return result


def main():
    for k,r in receipts.items():
        if r.get('sha256') and not k.endswith('scan'):
            path(k)
    scene=json.loads((BASE/'union_square.json').read_text())
    point,=[x for x in records('M089') if x['number']=='1676']
    xy=np.asarray(forward.transform(*point['shape']['coordinates']))-forward.transform(*scene['center'])
    assert max(abs(xy-fixed['xy']))<.0001
    assert all(records(k)['data']['share_license_status']=='CC0' for k in ['CMA1','CMA2'])
    center=np.array(Transformer.from_crs(4326,6347,always_xy=True).transform(*scene['center']))+fixed['xy']
    result=dict(approved=False,washington=dict(parks_id=1676,system=point['system'],xy=fixed['xy'],
                lonlat=point['shape']['coordinates'],historic_xy=None,dedicated=point['dedicated'][:10]),
                surveys=[survey(layer,center) for layer in ('9306','4920')],
                corners=corners(),directories=directories())
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
