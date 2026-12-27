"""Verify pilot sidecars, measure cameras and flag visible pixels below target masks."""
from pathlib import Path
import json
import sys
import hashlib
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
build=Path(sys.argv[1])
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
profile=read(here.parent/'section/profile.json')
poses=read(here.parents[1]/'seventeenth/pilots/poses.json')+[read(here/'pose.json')]
expected=read(here/'stations.json')
out={'app':sha(build/'pack/index.html'),'views':{}}
for pose in poses:
    key=pose['key']
    name=key[:2]+'-2024-07-01-'+key
    controls={}
    for mode in ['level','survey','level-study','survey-study']:
        path=build/'grades'/mode
        r=read(path/(name+'.json'))
        study=mode.endswith('-study')
        shifted=mode.startswith('survey')
        assert r['eye'][:2]==pose['eye'][:2] and r['target']==pose['target']
        assert r['eye'][2]==(profile[key]['relative'] if shifted else 1.65)
        assert r['stable']==3 and r['hfov']==55 and not r['inside']
        assert r['alternative']==(pose['bin'] if study else '')
        labels={row['code']:row['bin'] for row in r['rows']}
        assert labels[r['center']]==pose['bin']
        arrays={}
        for k in ['color','id','depth','trace','map']:
            img=path/f'{name}-{k}.png'
            assert sha(img)==r['sha256'][k]
            if k in ('id','depth'):
                arrays[k]=np.asarray(Image.open(img).convert('RGB'),dtype='int32')@[65536,256,1]
            if k in ('map','trace'):
                assert controls.setdefault(k,sha(img))==sha(img)
        ids=arrays['id']
        mask=ids==r['center']
        assert mask[240,360] and np.array_equal(ids>0,arrays['depth']>0)
        last=np.where(mask.any(0),479-mask[::-1].argmax(0),-1)
        below=(ids>0)&(last>=0)&(np.arange(480)[:,None]>last)
        center=arrays['depth'][240,360]/1000
        row={'center_m':center,'target_px':int(mask.sum()),'bottom_at_x360':int(last[360]),
             'other_px_below':int(below.sum()),'other_cols_below':int(below.any(0).sum())}
        if key in expected:
            prediction=expected[key]['projection'][int(shifted)]['glb_360_240_m' if study else 'proxy_360_240_m']
            row['error_mm']=int(round(1000*(center-prediction)))
            assert abs(row['error_mm'])<=3
        out['views'][key+'_'+mode]=row
        print(key,mode,row)
s=json.dumps(out,indent=2)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(s)
else:
    assert s==(here/'frames.json').read_text()
