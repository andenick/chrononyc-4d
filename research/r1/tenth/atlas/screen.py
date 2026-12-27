"""Private candidate check using existing PNG masks. No browser or network required."""
from pathlib import Path
import json
import hashlib
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
frames, transfer = map(Path,sys.argv[1:3])
checks = json.loads((transfer/'transfer.json').read_bytes())
anchors = json.loads((HERE/'anchors.json').read_bytes())


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


report={'app':checks['app'],'approved':False,'sites':{}}
for site,xy in [('union_square',anchors['washington']['xy']),('astoria_33_31',anchors['corners'][0]['xy'])]:
    root = frames/site
    state = json.loads((root/'result.json').read_bytes())
    assert state['index']==checks['app'] and not state['accepted'] and not state['public'] and not state['errors']
    assert digest(root/'result.json')==checks['areas'][site]['result']
    for section in ['maps','images']:
        for f,h in state[section].items():
            assert digest(root/f)==h
    support=[]
    subjects={}
    if site=='astoria_33_31':
        aliases={x['bin'] for x in anchors['corners']}
        records=json.loads((HERE.parents[2]/'expansion'/(site+'.json')).read_bytes())
        subjects={f['bin']:f['id'] for f in records['features'] if f.get('bin') in aliases}
        assert len(subjects)==5
    for trace in state['traces']:
        m=trace['frame']
        if not trace['screen']:
            continue
        assert trace['selected']==m['selected']
        assert m['included']==(m['selected'] in m['ids']) and len(set(m['ids']))==len(m['ids'])
        if '-subject-' in trace['screen'] and subjects:
            key=trace['screen'].rsplit('-',1)[1].split('.')[0]
            assert trace['selected']==subjects[key]
        if 'time-' in trace['screen']:
            if site=='union_square':
                assert m['included']==(m['date']=='2026-12-26')
            else:
                for row in anchors['corners']:
                    assert (subjects[row['bin']] in m['ids'])==(int(m['date'][:4])>row['lot_year'])
        if '-map-' not in trace['screen']:
            continue
        img=np.asarray(Image.open(root/f"map-{m['year']}.png").convert('RGB'))
        mask=(img==[255,173,96]).all(axis=2)
        window=m
        support.append(mask)
    assert len(support)==5 and all(np.array_equal(s,support[0]) for s in support)
    rows,cols=np.nonzero(support[0])
    h,w=support[0].shape
    points=np.column_stack((cols+.5-w/2,h/2-rows-.5))
    q=points*(window['width']/w)+[window['cx'],window['cy']]
    _,axes=np.linalg.eigh(np.cov(q.T))
    angle=np.degrees(np.arctan2(*axes[:,1]))%180
    error=float(np.linalg.norm(xy-q.mean(axis=0)))
    assert error<window['width']/w
    if site=='union_square':
        assert abs(angle-28)<1
    report['sites'][site]=dict(images=len(state['images']),maps=len(state['maps']),
        result=digest(root/'result.json'),ink_pixels=len(q),center_delta_m=round(error,5),
        long_axis_deg=round(float(angle),4),transfer=digest(transfer/(site+'.jpg')))
print(json.dumps(report,indent=2))
