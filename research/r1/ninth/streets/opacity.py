"""Compare private browser runs for the alpha regression. No rendering or file writes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import numpy as np
from PIL import Image

from acquire import HERE, AREAS, digest


def run(folder,html,slug):
    directory=folder/slug
    record=json.loads((directory/'browser.json').read_bytes())
    assert not record['errors'] and record['app']==digest(html.read_bytes())
    files=record['files']
    assert all(digest((directory/f).read_bytes())==sha for f,sha in files.items())
    frames=json.loads((directory/'frames.json').read_bytes())
    assert all(r['sha256']==files[r['frame']] and r['slug']==slug for r in frames)
    return files, {r['frame']:r for r in frames}


def compare(first,second,slug):
    before,old=run(first/'test',first/'Sightlines.html',slug)
    after,new=run(second/'test',second/'out/Sightlines.html',slug)
    assert set(before)==set(after) and set(old)==set(new)
    assert [f for f in before if f not in new and before[f]!=after[f]]==['frames.json']
    different={}
    colors={}
    by_role=Counter()
    for f,r in new.items():
        assert {k:v for k,v in old[f].items() if k!='sha256'}=={k:v for k,v in r.items() if k!='sha256'}
        if before[f]==after[f]:
            continue
        assert r['mode']=='both' and r['canvas']=='scene'
        by_role[r['role']]+=1
        with Image.open(first/'test'/slug/f) as a, Image.open(second/'test'/slug/f) as b:
            assert a.size==b.size==(900,560)
            oldrgb=np.asarray(a.convert('RGB'),dtype=np.int16)
            newrgb=np.asarray(b.convert('RGB'),dtype=np.int16)
            diff=np.abs(oldrgb-newrgb)
            if f.startswith(('028-orbit-o150-', '062-earlier-o330-')):
                bg=np.array([20,37,49])
                mint=np.array([104,215,191])
                alpha={'9306':.47,'4920':.75}[r['id']]
                expected=np.floor(bg*(1-alpha)+mint*alpha+0.5).astype(int)
                # Diagnostic for a single ground return on empty dark background.
                # Overlapping points and partially covered samples also occur.
                sample=newrgb[(oldrgb==mint).all(axis=2)]
                count=int((sample==expected).all(axis=1).sum())
                assert count>100
                colors[r['id']]=dict(frame=f,alpha=alpha,expected=expected.tolist(),
                                     old_mint=len(sample),matching=count)
            count=int(np.any(diff,axis=2).sum())
            assert count>0
            different[f]=dict(pixels=count,mean_rgb=round(float(diff.mean()),3),old=before[f],new=after[f])
    assert by_role['orbit']==11 and by_role['earlier']==12
    assert new[next(f for f in new if '-prior-' in f)]['sha256']==new[next(f for f in new if '-recovered-' in f)]['sha256']
    assert len(colors)==2
    return dict(color_tests=colors,frames=len(old),changed=len(different),roles=dict(by_role),changes=different)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('slugs',nargs='*')
    opts=parser.parse_args()
    first=opts.scratch/'opacity'
    current=opts.scratch
    pins=json.loads((HERE/'../view/inputs.json').read_text())
    assert digest((current/'out/packet.json').read_bytes())==pins['payload']
    print(json.dumps(dict(prior=digest((first/'Sightlines.html').read_bytes()),
                          current=digest((current/'out/Sightlines.html').read_bytes()),payload=pins['payload'],
                          areas={slug:compare(first,current,slug) for slug in (opts.slugs or AREAS)}),indent=2))
