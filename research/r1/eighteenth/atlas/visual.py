"""Independent raster ID and fixed grade comparison on the pinned A and B builds."""
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image

from analysis import ROOT, digest, read

BINS = {'bankcorner':'1017788','bankfront':'1017788','north31':'4009053','south31':'4008898'}


def check(path):
    outputs = dict(launcher=digest(path/'pack/index.html'), holds=True,views={})
    for key,binid in BINS.items():
        runs={}
        masks={}
        for mode in ('level','survey','level-study','survey-study'):
            p,=(path/'grades'/mode).glob('*-2024-07-01-'+key+'.json')
            data=read(p)
            uid=data['focus']
            row,=[row for row in data['rows'] if row['code']==uid]
            assert row['bin']==binid and data['center']==uid
            for k,h in data['sha256'].items():
                assert digest(p.with_name(p.stem+'-'+k+'.png'))==h
            raw=np.array(Image.open(p.with_name(p.stem+'-id.png')),dtype=int)
            m=(raw[:,:,:3]@[65536,256,1])==uid
            assert int(m.sum())==data['counts'][str(uid)] and m[240,360]
            y,x=np.nonzero(m)
            masks[mode]=m
            runs[mode]=dict(sidecar=digest(p),eye=data['eye'],n=len(x),
                            extrema=[int(v) for v in (x.min(),y.min(),x.max(),y.max())])
        changes={}
        for a,b in [('level','survey'),('level-study','survey-study'),('survey','survey-study')]:
            left,right=masks[a],masks[b]
            changes[a+' to '+b]=dict(lost=int((left&~right).sum()), gained=int((right&~left).sum()))
        outputs['views'][key]=dict(runs=runs,delta=changes,page=digest(path/'grades'/(key+'.jpg')),profile=digest(path/'grades'/(key+'.png')))
    return outputs


if __name__=='__main__':
    assert __debug__
    path=Path(sys.argv[1])
    outputs={run:check(path/run) for run in ('a','b')}
    comparisons=[]
    for key in BINS:
        assert outputs['a']['views'][key]['profile']!=outputs['b']['views'][key]['profile']
        paths=sorted((path/'a/grades').glob('*/*-'+key+'-*.png'))
        assert len(paths)==20
        for p in paths:
            h=digest(p)
            assert h==digest(path/'b'/p.relative_to(path/'a'))
            comparisons.append(h)
    assert len(comparisons)==80
    for run,label in [('a','visual.json'),('b','visual-b.json')]:
        if '--print' in sys.argv:
            print(json.dumps(outputs[run],indent=2))
        else:
            assert outputs[run]==read(ROOT/label)
    print('All 32 views reproduced, 80 A and B pass comparisons identical.')
