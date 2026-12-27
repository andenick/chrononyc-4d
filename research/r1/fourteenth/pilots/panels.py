"""Compare actual browser canvases with all 56 pilot crops, independently of app-selected metadata."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def tile(f):
    with Image.open(f) as im:
        a=np.asarray(im.convert("L").resize((64,64),Image.Resampling.BOX),dtype=float).ravel()
    a-=a.mean()
    return a/np.linalg.norm(a)


def check(app):
    frames=app/'frames'
    log=json.loads((frames/'audit.json').read_bytes())
    assert not log['accepted'] and not log['public'] and not log['errors']
    digest=sha256((app/'pack/index.html').read_bytes()).hexdigest()
    assert digest==log['app']
    windows={'2126638':2024,'2124572':2014,'3395389':2010,'3349056':2006}
    paths=sorted(f for b in windows for f in (app.parent/'crops'/b).glob('*.png'))
    assert len(paths)==56
    bank=np.stack([tile(f) for f in paths])
    out={'app':digest,'candidates':len(paths)}
    for b,threshold in windows.items():
        item=log['cases'][b]
        assert len(item['images'])==14 and len(item['dates'])==32
        scores=[]
        for view in item['images']:
            for key,p in zip(('pinned','match'),view['panels'][:2]):
                f=frames/p
                assert sha256(f.read_bytes()).hexdigest()==log['files'][p]
                values=bank@tile(f)
                order=np.argsort(values)
                top=paths[order[-1]]
                assert (top.parent.name,int(top.stem))==(b,view[key])
                scores.append((values[order[-1]],values[order[-1]]-values[order[-2]]))
        active=[int(y) for y,v in item['dates'].items() if v]
        out[b]={'observations':len(scores),'min_corr':round(float(min(s[0] for s in scores)),5),
                'min_margin':round(float(min(s[1] for s in scores)),5),
                'first_active':min(active),'active_before_recommended_sample':[y for y in active if y<threshold]}
    # Check the neighboring BIN separately from the selected UID. The app
    # doubles the 256-pixel grid in a 512-pixel canvas.
    events=json.loads(Path(__file__).with_name('events.json').read_bytes())
    for bn,rgb in [('2124572',(42,149,142)),('2124436',(36,59,76))]:
        x,y=[round(v*2) for v in events[bn]['minford_center']]
        present=[]
        for row in log['cases']['2124572']['images']:
            f=frames/row['panels'][2]
            assert sha256(f.read_bytes()).hexdigest()==log['files'][f.name]
            with Image.open(f) as im:
                sample=np.asarray(im.convert("RGB").crop((x-4,y-4,x+5,y+5)))
            if np.all(sample==rgb,axis=-1).mean()>.75:
                present.append(row['year'])
        out['minford_'+bn+'_filled']=present
    # Diagnostic for view size and brightness. Neither group is a face label.
    shot=frames/'3349056-3d-2024.jpg'
    assert sha256(shot.read_bytes()).hexdigest()==log['files'][shot.name]
    with Image.open(shot) as im:
        r,g,b=np.moveaxis(np.asarray(im)[:,:1080].astype(int),-1,0)
    mask=(r>=g+75)&(r>=b+100)&(g>=b+18)
    out['union_orange_count_by_R_gt']={str(v):int((mask&(r>v)).sum()) for v in (130,195,215,225,230)}
    return out


if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),indent=2))
