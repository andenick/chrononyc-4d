"""Replay fixed poses. Preserve losses on the obstructed scene and out-of-score diagnostics."""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image

from qa_r1ak_ground import PLAN,DATA,RUNS
from r1ai_surface import check_draw
from r1ah_light import camera,pin,read,measure
from r1aj_day import compare,SUN,RAIN

PREV=DATA.parent/'thirtysixth'


def replay(full,root,previous,out):
    report=read(root/'report.json')
    build=read(DATA/'build.json')
    pins=read(DATA.parents[2]/'viewer/src/scene/aerialPins.json')
    if (report['errors'] or not report['passed'] or report['index']!=build['index.html']
            or any(pin(full/name)!=value for name,value in [*build.items(),*pins.items()])):
        raise ValueError('Bad capture or wrong build')
    if (any(pin(PREV/k)!=v for k,v in PLAN['previous'].items())
            or pin(previous)!=read(PREV/'verification.json')['captures']['probe']['report']):
        raise ValueError('Prior receipts')
    prior=read(previous)['events']
    ev=report['events']
    modes=PLAN['modes']
    passes=modes+['alone']
    if set(ev)!={k+'-'+m for k in RUNS for m in passes} or set(report['controls'])!=set(RUNS):
        raise ValueError('Incomplete conditions')
    if camera(ev['above-all'])==camera(ev['reserve-all']):
        raise ValueError('Repeated camera')
    summary={}
    for pose,keys in zip(PLAN['poses'],[list(RUNS)[:4]+['return'],list(RUNS)[4:8]],strict=True):
        groups={}
        ref=ev[keys[0]+'-all']
        for k in keys:
            baseline={'old':'earlier','new':'later','first':'original','return':'reserve'}.get(k,k)
            controls=report['controls'][k]
            a,b=int(controls['visible']),int(controls['total'])
            if (not 0<a<=b or controls['low']!=str(2*a<b).lower() or f'{100*a/b:.1f}%' not in controls['text']
                    or pin(root/(k+'-check.jpg'))!=controls['page']):
                raise ValueError('Reading changed')
            for mode in passes:
                item=ev[k+'-'+mode]
                check_draw('terrain' if mode=='alone' else mode,item,normal=0)
                if (camera(item)!=camera(ref) or item['inventory']!=ref['inventory'] or
                        item['weather']!=ref['weather'] or not item['weather'].startswith('2026-07-07') or
                        (mode=='tag' and item['sha256']!=ev[keys[0]+'-tag']['sha256'])):
                    raise ValueError((k,mode))
                if pose=='blocked' and mode!='alone' and k!='return':
                    old=prior[baseline+'-'+mode]
                    if camera(item)!=camera(old) or item['sha256']!=old['sha256']:
                        raise ValueError(('Prior camera or frame changed',k,mode))
            g=measure(full,root,ev,k,runs=RUNS,passes=passes,
                      levels=dict.fromkeys(passes,0),sun=SUN,rain=RAIN)
            auxiliary=g['frames'].pop('alone')
            if k!='return':
                groups[k]=g
            families=ev[k+'-terrain']['families']
            if not families or families!=ev[k+'-alone']['families']:
                raise ValueError('Draw families')
            def rgb(mode):
                with Image.open(root/(k+'-'+mode+'.png')) as im:
                    return np.array(im.convert('RGB'))
            summary[k]=dict(visible=a,total=b,percent=round(100*a/b,3),families=families,
                            changed=int((rgb('terrain')!=rgb('alone')).any(axis=2).sum()),
                            sample_delta=int(np.count_nonzero(auxiliary!=g['frames']['terrain'])))
        path=out/(pose+'.csv')
        compare(full,groups,ref,path)
        if pose=='blocked' and pin(path)!=pin(PREV/'scores.csv'):
            raise ValueError('Old decisions changed')
    delta={}
    for mode in passes:
        def frame(group):
            with Image.open(root/(group+'-'+mode+'.png')) as im:
                return np.asarray(im.convert('RGBA'),int)
        a,b=frame('reserve'),frame('return')
        y,x=np.where((a!=b).any(axis=2))
        same=ev['reserve-'+mode]['sha256']==ev['return-'+mode]['sha256']
        delta[mode]=dict(identical=same,changed=len(x),peak=int(abs(a-b).max()),
                         box=[int(v) for v in (x.min(),y.min(),x.max(),y.max())] if len(x) else None)
    summary['return']['comparison']=delta
    summary['return']['passed']=delta['all']['identical']
    print('Ordinary return',delta['all'])
    (out/'visibility.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':
    replay(*map(Path,sys.argv[1:]))
