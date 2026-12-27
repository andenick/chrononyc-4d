"""Check transport, receipt coverage and projection changes; assemble unwarped review sheets."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageFont,ImageDraw

cv2.setNumThreads(1)


def index(folder):
    doc=json.loads((folder/'audit.json').read_bytes())
    assert not doc['errors'] and not doc['accepted'] and not doc['public']
    for key,pin in doc['files'].items():
        assert sha256((folder/key).read_bytes()).hexdigest()==pin
    rows={r['id']:r for r in doc['records']}
    assert len(rows)==len(doc['records'])
    return doc,rows


def score(doc,t,r,source,render):
    # Reconstruct straight from source bounds, without importing browser transforms.
    y=int(r['epoch'])
    image=cv2.imread(str(source))
    got=cv2.imread(str(render))
    jj,ii=np.mgrid[0:800:3,0:800:3].astype(np.float32)
    h,w=image.shape[:2]
    if y==1912:
        x0,y0,x1,y1=[0,0,w,h] if r['id'].endswith('page') else t['box']
        d=max(x1-x0,y1-y0)/800
        x=(ii+.5-400)*d+(x0+x1)/2-.5
        z=(jj+.5-400)*d+(y0+y1)/2-.5
        ok=(x>x0+2)&(x<x1-2)&(z>y0+2)&(z<y1-2)
    else:
        record=next((v for v in doc['records'] if v['id']==t['uid']),t)
        pts=np.asarray([v for part in record['parts'] for ring in part for v in ring])
        u,v=(pts.min(0)+pts.max(0))/2
        d=max(76,1.28*np.ptp(pts,axis=0).max())
        if t['bin']=='3347227':
            d=72
        if doc['slug']=='union_square':
            u,v,d=-57,116,92
        if doc['slug']=='astoria_33_31':
            u,v,d=0,2,116
        a,b,c,e=doc['box']
        xx=u+(ii+.5-400)*d/800
        yy=v-(jj+.5-400)*d/800
        x=(xx-a)/(c-a)*w-.5
        z=(e-yy)/(e-b)*h-.5
        ok=(x>1)&(z>1)&(x<w-2)&(z<h-2)
        if r['id'].endswith('gap'):
            ok&=ii<389
        for ring in doc.get('masks',{}).get(str(y),{}).get('rings',[]):
            q=np.array(ring)
            valid=np.ones_like(ok,dtype='uint8')
            screen=((q-[u,v])*[800/d,-800/d]+400)/3
            cv2.fillPoly(valid,[np.round(screen).astype('int32')],0)
            ok&=cv2.erode(valid,np.ones((5,5),dtype='uint8'))>0
    def error(shift):
        expected=cv2.remap(image,(x+shift).astype('f'),z.astype('f'),cv2.INTER_LINEAR)
        return round(float(np.abs(got[::3,::3][ok].astype(float)-expected[ok]).mean()),4)
    return dict(n=int(ok.sum()),mae=error(0),wrong=error(12))


def main(pack,previous,folder,out):
    out.mkdir(exist_ok=True,parents=True)
    old,first=index(previous)
    receipt,final=index(folder)
    assert receipt['app']==sha256((pack/'index.html').read_bytes()).hexdigest()
    assert len(first)==143 and len(final)==163 and first.keys()<=final.keys()
    changed=defaultdict(list)
    groups=defaultdict(list)
    for key,r in final.items():
        groups[r['case']].append(r)
        if key in first:
            for k,v in r['panels'].items():
                if v!=first[key]['panels'][k]:
                    changed[k].append(key)
    audit={}
    pages={}
    font=ImageFont.truetype('DejaVuSans.ttf',22)
    for bn,batch in groups.items():
        area=batch[0]['area']
        doc=json.loads((pack/'review'/area/'scene.json').read_bytes())
        t,=[r for r in doc['sections']['cases'] if r['bin']==bn]
        for row in batch:
            key=row['id']
            img=row['epoch']
            if not (key.endswith('-'+img) or key.endswith(('-page','-gap'))):
                continue
            item=next(p for p in doc['sections']['plates'] if bn in p['bins']) if img=='1912' else doc['images'][img]
            assert sha256((pack/item['path']).read_bytes()).hexdigest()==item['sha256']
            audit[key]=score(doc,t,row,pack/item['path'],folder/area/row['panels']['photo'])
        for i in range(0,len(batch),10):
            records=batch[i:i+10]
            name=f'{bn}-{i//10+1}.jpg'
            canvas=Image.new('RGB',(1932,366*((len(records)+1)//2)),'#091620')
            label=ImageDraw.Draw(canvas)
            for j,r in enumerate(records):
                x,y=j%2*966,j//2*366
                title=r['id']+'   /   '+r['axis']+'   /   '+r['flight']+'   /   '+r['epoch']
                label.text((x+6,y+5),title,font=font,fill='#ffcc83')
                for col,k in enumerate(['photo','plan','profile']):
                    with Image.open(folder/area/r['panels'][k]) as im:
                        im.thumbnail((314,314),Image.Resampling.LANCZOS)
                        canvas.paste(im,(x+col*318+5,y+39))
            canvas.save(out/name,quality=92)
            pages[name]=[r['id'] for r in records]
    stats=dict(public=False,accepted=False,previous=old['app'],app=receipt['app'],changes=changed,
               pages=pages,sources=audit)
    (out/'index.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(len(audit),'sources',len(pages),'sheets',len(final),'records')
    print('Changes',[(k,len(v)) for k,v in changed.items()])
    print('By error',sorted(audit.items(),key=lambda v:-v[1]['mae'])[:5])
    print('Weakest offset control',min(x['wrong']-x['mae'] for x in audit.values()))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ['pack','previous','folder','out']:
        cli.add_argument(k,type=Path)
    main(**vars(cli.parse_args()))
