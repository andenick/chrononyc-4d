"""Second comparison of the same rotated camera. This is post hoc."""
import sys
from pathlib import Path
import json
import numpy as np
from r1ah_light import ROOT, pin, camera, read, score, measure
from qa_r1ah_challenge import PASSES

RUNS={'reserve':(45,1996),'control':(45,1951)}


def verify(mode,draw,normal=.425):
    if mode not in PASSES:
        raise ValueError('Unknown mode')
    for surface,off in [('model','ground'),('terrain','models')]:
        values=draw['covers'][surface]
        count=sum(values.values())
        if surface=='model' and mode=='image':
            if count or draw['tagDraws']:
                raise ValueError('Mesh in aerial')
            continue
        expected=0 if mode in ('none',off) else normal
        if (len(values)!=1 or count<=0 or not abs(float(next(iter(values)))-expected)<=1e-6
                or (surface=='model' and count!=draw['tagDraws'])):
            raise ValueError((surface,mode,values))


def challenge(full,qa):
    root=qa/'challenge'
    report=read(root/'report.json')
    before=read(qa/'light/report.json')
    if (report['errors'] or not report['passed'] or pin(full/'index.html')!=report['index']
            or report['index']!=read(ROOT/'design.json')['pilot']
            or pin(ROOT/'light.csv')!=read(ROOT/'challenge.json')['after']):
        raise ValueError('Mismatched challenge')
    events=report['events']
    old=before['events']['reserve-all']
    result={'posthoc':True,'approved':False,'rows':[],'identical':{}}
    for group in RUNS:
        for mode in PASSES:
            draw=events[group+'-'+mode]
            verify(mode,draw)
            if (camera(draw)!=camera(old) or draw['inventory']!=old['inventory']
                    or draw['weather']!=old['weather']):
                raise ValueError('Pose or conditions drifted')
            if group=='control' and mode not in ('ground','models'):
                result['identical'][mode]=draw['sha256']==before['events']['reserve-'+mode]['sha256']
        g=measure(full,root,events,group,runs=RUNS,passes=PASSES,levels={'models':0,'none':0})
        for mode,frame in g['frames'].items():
            for population,mask in [('whole',np.ones_like(g['interior'])),('interior',g['interior'])]:
                counts=score(frame,g['alts'],mask)
                vec=np.corrcoef(np.array([frame,*g['alts']])[:,mask])[0,1:]
                ix=1+int(np.argmax(vec[1:]))
                result['rows'].append(dict(year=g['year'],mode=mode,population=population,
                    rival=g['names'][ix],gap=round(float(vec[0]-vec[ix]),7),**counts))
    if not all(result['identical'].values()):
        raise ValueError('1951 camera replay mismatch')
    return result


if __name__=='__main__':
    result=challenge(*map(Path,sys.argv[1:]))
    print(json.dumps(result,indent=2))
    if not all(r['passed'] for r in result['rows']):
        raise SystemExit(1)
