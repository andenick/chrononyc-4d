"""Compare both halves of the offline atlas and the reference against the expected inputs."""
import csv
import json
import sys
from pathlib import Path
from PIL import Image
import numpy as np
from r1ag_display import gray,compare,SITES,sha


def inspect(site,qa,out,prior=None):
    root=qa/'atlas'
    frames=json.loads((root/'report.json').read_bytes())['frames']
    catalogs={tag:json.loads((site/'review/archive'/(area+'.json')).read_bytes())
              for tag,area in zip(('BK','BX','MN','QN'),SITES,strict=True)}
    rows=[]
    for name,state in frames.items():
        width,tag,rest=name.split('-',2)
        catalog=catalogs[tag]
        area=catalog['area']
        cards=catalog['cards']
        view=state['view']
        a='1924-1924' if view=='records' else '1924-2026'
        b='1924-2026' if view=='records' else view+'-2026'
        card=cards[-1] if rest=='register' else cards[0]
        if rest.endswith(('-card','-plate','-zoom')):
            card=next(c for c in cards if c['key']==rest.rsplit('-',1)[0])
        src=[qa/'areas'/f'{area}-{a}.jpg',qa/'areas'/f'{area}-{b}.jpg',site/card['path']]
        dom=state['decoded']
        for i,path in enumerate(src):
            if sha(path)!=dom[i]['sha256']:
                raise ValueError((name,path))
        if state['dialog']:
            continue
        x,y,w,h=state['bounds']
        frame=gray(root/(name+'.jpg'),1.25)
        regions=[(x,y,x+w/2-21,y+h),(x+w/2+21,y,x+w,y+h),state['crop']]
        for i,kind in enumerate(['left','right','plate']):
            metrics=compare(frame,src[i],dom[i]['bounds'],regions[i],rotate=i==2 and card['key'] in ('arch1894.jpg','rand1895.jpg'))
            rows.append(dict(frame=name,part=kind,file=src[i].name,**metrics))
    def write(name,data):
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(data)
    write('display.csv',rows)
    print(len(frames)*3,'DOM inputs,',len(rows),'visible samples')
    for kind in ('left','right','plate'):
        print(kind,min((r['r'],r['frame']) for r in rows if r['part']==kind))
    if prior:
        old=json.loads((prior/'report.json').read_bytes())['items']
        new=json.loads((qa/'areas/report.json').read_bytes())['items']
        assert len(new)==20 and old.keys()==new.keys()
        rows=[]
        for name,r in new.items():
            assert r['state']==old[name]['state'] and r['text']==old[name]['text']
            def pixels(root,meta):
                assert sha(root/name)==meta['sha256']
                with Image.open(root/name) as im:
                    return np.asarray(im,dtype=np.int16)[80:,:920]
            diff=np.abs(pixels(prior,old[name])-pixels(qa/'areas',r))
            rows.append(dict(name=name,before=old[name]['sha256'],after=r['sha256'],
                             max=int(diff.max()),over8=int((diff.max(2)>8).sum())))
        write('map-diff.csv',rows)
        print('Maximum channel difference',max(r['max'] for r in rows))


if __name__=='__main__':
    inspect(*map(Path,sys.argv[1:]))
