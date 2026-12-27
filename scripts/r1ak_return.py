"""Inspect the return discrepancy on both builds before and after a clock refresh."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from qa_r1ak_return import RUNS,DATA
from r1ah_light import camera,read,pin
from r1ai_surface import check_draw

def compare(a,b):
    with Image.open(a) as first,Image.open(b) as second:
        delta=np.abs(np.array(first.convert('RGBA'),int)-np.array(second.convert('RGBA'),int))
    y,x=np.where(delta.any(2))
    return dict(equal=pin(a)==pin(b),changed=len(x),peak=int(delta.max()),
                box=[int(v) for v in (x.min(),y.min(),x.max(),y.max())] if len(x) else None)


def study(qa):
    old=read(qa/'ground/report.json')['events']
    result={}
    for build,manifest in [('full','build.json'),('fixed','fixed.json')]:
        path=qa/build
        report=read(path/'report.json')
        if not report['passed'] or report['errors'] or report['index']!=read(DATA/manifest)['index.html']:
            raise ValueError('Capture '+build)
        rows=result[build]={}
        for k in RUNS:
            reference='above' if k in ('above','refresh') else 'reserve'
            for mode in ('all','repeat'):
                name=f'{k}-{mode}'
                item=report['events'][name]
                check_draw(mode,item,0)
                prior=old[reference+'-all']
                if (camera(item)!=camera(prior) or item['sha256']!=pin(path/(name+'.png'))
                    or any(item[field]!=prior[field] for field in
                           ('area','year','clock','image','weather','inventory','width','height','idle','ground'))):
                    raise ValueError((build,name))
            before=qa/'ground'/(reference+'-all.png')
            current=path/(k+'-all.png')
            rows[k]=dict(original=compare(before,current),
                         repeat=compare(current,path/(k+'-repeat.png')),
                         draws=report['events'][k+'-all']['tagDraws'])
        rows['roundTrip']=compare(path/'reserve-all.png',path/'return-all.png')
        rows['clockEffect']=compare(path/'return-all.png',path/'settled-all.png')
    return result


if __name__=='__main__':
    print(json.dumps(study(Path(sys.argv[1])),indent=2))
