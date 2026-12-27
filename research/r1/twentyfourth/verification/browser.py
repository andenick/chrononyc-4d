"""Secondary review of stored Chromium outputs. Does not launch or drive a browser."""
from pathlib import Path
import csv, json, sys
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from audit import HERE, read, sha, SNAP, unique, same_keys


def eligible(row,day):
    return any(a<=day<=b for span in row['review'].split('|') if span for a,b in [span.split('..')])


def stroke_score(im,rings,center,scale,gold=False):
    # Screen coords for the saved 1380x1060 desktop. Work from frame/camera dimensions.
    origin=np.array([516,563.5]) if not gold else np.array([517.5,561.5])
    extent=np.concatenate(rings)
    if not gold:center=(extent.min(0)+extent.max(0))*.5
    lines=[]
    for ring in rings:
        path=(np.asarray(ring)-center)*[scale,-scale]+origin
        for a,b in zip(path,path[1:]):
            count=max(1,int(np.ceil(np.linalg.norm(b-a))))
            lines.append(np.linspace(a,b,count,endpoint=False))
    xy=np.concatenate(lines)
    r,g,b=np.moveaxis(im,-1,0)
    if not gold:mask=(r>142)&(r-g>42)&(r-b>65)&(g-b>15)
    else:mask=(r>175)&(g>133)&(r-g>8)&(r-b>78)
    dist=distance_transform_edt(~mask)
    def scan(offset):
        xx,yy=np.floor(xy+[offset,0]).astype(int).T
        assert xx.min()>=0 and yy.min()>=0 and xx.max()<1032 and yy.max()<1060
        return round(float((dist[yy,xx]<=3).mean()),4)
    return dict(samples=len(xy),support=scan(0),east20px=scan(20))


def disposition(row,day,ref,book):
    u=row['id']
    span=ref['holds']['ranges'].get(u)
    if span and span[0]<=int(day[:4])<=span[1]: return 'Disputed interval'
    if u in ref['holds']['permanent']:return 'Disputed geometry or date'
    if eligible(book[u],day):return 'Date eligible'
    if u in ref['restrictions']['sentinel']:return 'Unverified 1800 date'
    if row['kind']=='historic':
        a,b=row.get('built'),row.get('end')
        if not a or not b:return 'Incomplete date range'
        if a>b:return 'Reversed dates'
        if b-a<2:return 'No full year between dates'
    if row['kind']=='monument' or any(u in keys for keys in ref['restrictions'].values()):
        return 'Inventory snapshot only'
    return 'Outside date range'


def check(root):
    folder=root/'capture'
    receipt=read(folder/'report.json')
    ref=read(HERE/'revised.json')
    book=unique(csv.DictReader((HERE/'revised.csv').read_text().splitlines()),'uid')
    assert receipt['index']==ref['inputs']['pack/index.html']==sha(root/'pack/index.html')
    assert not receipt['errors']
    images=receipt['shots']
    assert len(images)==44 and set(images)=={p.stem for p in folder.glob('*.jpg')}
    dims=Counter()
    for label,pin in images.items():
        p=folder/(label+'.jpg')
        assert sha(p)==pin
        with Image.open(p) as im:
            dims[str(im.size)]+=1
            im.verify()
    out=dict(accepted=False,public=False,report=sha(folder/'report.json'),pack=receipt['index'],
             browser=receipt['browser'],sizes=dims,selections={},map={},filters=0,cleared=0)
    def pixels(label):return np.asarray(Image.open(folder/(label+'.jpg')).convert('RGB'),dtype=np.int16)
    reasons=Counter()
    same_keys(receipt['areas'],ref['areas'])
    for slug,area in receipt['areas'].items():
        sc=read(root/'pack/review'/slug/'scene.json')
        rows=unique(sc['records'])
        src=ref['areas'][slug]
        num=src['total']-len(rows)
        assert area['extra'].startswith(str(num)+' of '+str(src['total'])+' ')
        assert area['cleared']=='1951-07-01'
        out['cleared']+=1
        same_keys(area['filters'],ref['counts'])
        for iso,text in area['filters'].items():
            head,stamp,*body=text.splitlines()
            assert stamp==iso+' filter'
            route=src['routes']
            counts=[int(v.split()[0]) for v in head.split(' · ')]
            assert counts[:5]==[src['total'],len(rows),route['modern']+route.get('metadata',0),
                                route['modern'],route.get('metadata',0)]
            assert sum(counts[1:3]+counts[5:])==src['total']
            actual={k:int(v) for value in body if ' · ' in value for k,v in [value.split(' · ')]}
            assert sum(actual.values())==len(rows)
            assert actual.get('Date eligible',0)==sum(eligible(book[u],iso) for u in rows)
            expected=Counter(disposition(row,iso,ref,book) for row in rows.values())
            assert actual==dict(expected),(slug,iso,actual,expected)
            reasons.update(expected)
            out['filters']+=1
        w,s,e,n=sc['box']
        scale=3/(1.06*max((e-w)/1032,(n-s)/993))
        for bid,obs in area['observations'].items():
            record,=[r for r in rows.values() if r.get('bin')==bid and r['kind']!='historic']
            uid=record['id']
            assert uid in obs['detail']
            for side,day,reported in [('early',obs['date'],obs['selection']),('late',SNAP,obs['snapshot'])]:
                visible=eligible(book[uid],day)
                assert ('visible' if visible else 'withheld')==reported
                name=bid+'-'+side
                out['selections'][name]=dict(day=day,uid=uid,eligible=visible,
                    **stroke_score(pixels(name),[p[0] for p in record['parts']],None,scale))
        for case,m in zip(('follow',SNAP),area['map'],strict=True):
            uid=m['selected']
            assert m['date']==('1924-07-01' if case=='follow' else SNAP)
            assert m['year']==1924 and m['overlay'] and m['visible']==eligible(book[uid],m['date'])
            assert sum(eligible(book[u],m['date']) for u in rows)==m['count']
            assert m['w']==1011 and m['h']==865
            key=slug+'-map-'+case
            out['map'][key]=dict(eligible=m['visible'],uid=uid,count=m['count'],
                **stroke_score(pixels(key),[p[0] for p in rows[uid]['parts']],[m['x'],m['y']],m['s'],gold=True))
    assert out['filters']==84 and len(out['selections'])==28 and len(out['map'])==8
    out['dispositions']=reasons
    return out


if __name__=='__main__':
    result=check(Path(sys.argv[1]))
    for lane in ('selections','map'):
        for state in (True,False):
            rows=[(v['support'],v['east20px'],k) for k,v in result[lane].items() if v['eligible']==state]
            print(lane,state,len(rows),min(rows),max(rows),max(x[1] for x in rows))
    (HERE/'browser.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
