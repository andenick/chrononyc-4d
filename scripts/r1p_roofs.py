"""Evaluate rendered 2017 roof alternatives against retained first returns in the same axes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from PIL import Image
from shapely import Polygon, contains_xy, union_all


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def depth(path):
    a=np.asarray(Image.open(path),dtype=np.int64)
    assert a.shape[:2]==(480,720)
    packed=a[:,:,0]*65536+a[:,:,1]*256+a[:,:,2]
    return np.where(packed,300.-packed/1000.,np.nan)


def plate(root,area):
    def load(path):
        return json.loads(path.read_bytes())
    before=root/'frames'/(area+'-2017-07-01-plan')
    after=root/'survey'/(area+'-survey-plan')
    cameras=[load(p.with_suffix('.json')) for p in (before,after)]
    original,revised=cameras
    assert original['study'] is False and revised['study'] is True
    assert revised['rows'][0]['study']=='9306'
    for k in ('width','eye','target','matrix','projection','date'):
        assert original[k]==revised[k]
    assert original['eye'][2]==300 and original['date']=='2017-07-01'
    scene=load(root/'pack'/'review'/original['area']/'scene.json')
    item,=[r for r in scene['records'] if r['id']==original['rows'][0]['id']]
    fp=union_all([Polygon(q[0],q[1:]) for q in item['parts']])
    heights=[]
    for p,c in zip((before,after),cameras):
        path=p.parent/(p.name+'-depth.png')
        assert digest(path)==c['sha256']['depth']
        heights.append(depth(path))
    return original,fp,heights


def error(observed,predicted):
    delta=predicted-observed
    valid=np.isfinite(delta)
    a=np.abs(delta[valid])
    return dict(covered=len(a),missing=int((~valid).sum()),mae=round(float(a.mean()),4),
                p90=round(float(np.percentile(a,90)),4))


def measure(root,folder):
    result={}
    for area in ('bx','bk'):
        cam,fp,models=plate(root,area)
        x,y,_=cam['eye']
        s=720/cam['width']
        for survey in ('4920','9306'):
            file=folder/(cam['area']+'-'+survey+'.npy')
            obs=np.load(file,allow_pickle=False)
            assert obs.shape[1]==3 and np.isfinite(obs).all()
            entry=result[area+'-'+survey]={'sha256':digest(file)}
            inside=contains_xy(fp,*obs[:,:2].T)
            inset=contains_xy(fp.buffer(-1.5),*obs[:,:2].T)
            for key,mask in [('interior',inset),('edge',inside&~inset)]:
                u,v,z=obs[mask].T
                i=np.floor(360+(u-x)*s).astype(int)
                j=np.floor(240+(y-v)*s).astype(int)
                assert min(i)>=0 and min(j)>=0 and max(i)<720 and max(j)<480
                old,new=(m[j,i] for m in models)
                pair=np.isfinite(old)&np.isfinite(new)
                row=dict(samples=len(z),pilot=error(z,old),study=error(z,new),
                         same_pilot=error(z[pair],old[pair]),same_study=error(z[pair],new[pair]))
                entry[key]=row
                if key=='interior':
                    assert row['study']['covered']/len(z)>=.98
                    assert row['same_study']['mae']<row['same_pilot']['mae']
                    print(area,survey,len(z),row['same_pilot']['covered'],row['same_pilot']['mae'],row['same_study']['mae'])
    return result


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for k in ('root','folder','out'):cli.add_argument(k,type=Path)
    a=cli.parse_args()
    a.out.write_text(json.dumps(measure(a.root,a.folder),indent=2)+'\n')
