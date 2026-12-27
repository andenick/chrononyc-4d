"""Compare the two pilot builds with four mosaics, alternate claims and framebuffer counts."""
import sys
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, map_coordinates

from qa_r1al_ground import DATA, PLAN
from r1ah_light import camera, classify, pin, project, read
from r1ai_surface import check_draw
from r1aj_day import compare
from r1ak_return import compare as pixels


def meter(item):
    draws=int(item['stats'].split('Calls: ')[1])
    if not 0<draws<250 or item['mainDraws']!=3*draws:
        raise ValueError('Foreground draw mismatch')
    return draws


def validate(root,site,area):
    report=read(root/'report.json')
    if (not report['passed'] or report['errors'] or report['index']!=pin(site/'index.html')
            or report['area']!=area):
        raise ValueError(root)
    for k,v in report['pages'].items():
        if pin(root/(k+'.jpg'))!=v:
            raise ValueError(k)
    for k,e in report['events'].items():
        mode=k.partition('-')[2] or 'all'
        check_draw(mode,e,normal=0)
        if (pin(root/(k+'.png'))!=e['sha256'] or e['area']!=area or e['idle']!='yes'
                or e['clock']!=PLAN['clock'] or e['year']!=PLAN['year']
                or e['image']!=(int(k[:4]) if '-' in k else PLAN['years'][-1])
                or not e['weather'].startswith('2026-04-26') or e['ground']['uSnowCover']
                or abs(e['ground']['uRainWetness']-.16)>1e-6):
            raise ValueError(k)
    return report


def replay(full,root,area,out):
    report=validate(root,full,area)
    ev=report['events']
    years=PLAN['years']
    ref=ev[f'{years[0]}-all']
    low={'low','rapid','redraw'}
    states=low|{'high'}|{f'{y}-{m}' for y in years for m in ('all','repeat','tag','image')}
    controls=report['controls']
    required={'initial','before-resize','after-clock','after-resize'}|{f'{y}-check' for y in years}
    if (set(ev)!=states or set(controls)!=required or
            set(report['pages'])!=required|{k for k in states if not k.endswith(('-repeat','-tag'))}):
        raise ValueError('Incomplete sequence')
    for name,reading in controls.items():
        if name.startswith('after-'):
            if reading!={'text':''}:
                raise ValueError('Stale reading')
        else:
            a,b=int(reading['visible']),int(reading['total'])
            if (not 0<a<=b or reading['low']!=str(2*a<b).lower()
                    or f'{100*a/b:.1f}%' not in reading['text']):
                raise ValueError(name)
    if camera(ref)==camera(ev['low']):
        raise ValueError('Missing low pose')
    for name,e in ev.items():
        base=ev['low'] if name in low else ref
        if (camera(base)!=camera(e) or any(e[k]!=base[k] for k in
                ('inventory','weather','clock','sun','width','height'))):
            raise ValueError(name)
    u,v,y,x=project(full,area,ref)
    groups={}
    for year in years:
        if (ev[f'{year}-tag']['sha256']!=ev[f'{years[0]}-tag']['sha256']
                or controls[f'{year}-check']!=controls[f'{years[0]}-check']):
            raise ValueError('Footprint changed')
        with Image.open(root/f'{year}-tag.png') as im:
            mask=binary_erosion(classify(np.asarray(im.convert('RGB')))['ground'],np.ones((3,3),bool))
        frames={}
        for mode in ('all','image'):
            with Image.open(root/f'{year}-{mode}.png') as im:
                frames[mode]=map_coordinates(np.asarray(im.convert('L'),float),(y,x),order=1)
        groups[year]=dict(interior=mask[np.rint(y).astype(int),np.rint(x).astype(int)],
                          year=year,frames=frames)
    success=compare(full,groups,ref,out)
    repetitions={f'{y}-repeat':f'{y}-all' for y in years}
    repetitions.update(high=f'{years[-1]}-all',rapid='low',redraw='low')
    return dict(readings=controls,expectations=success,
                comparisons={k:pixels(root/(k+'.png'),root/(v+'.png')) for k,v in repetitions.items()})


def run(previous,first,last,qa,out):
    if any(pin(DATA.parent/'thirtyseventh'/k)!=v for k,v in PLAN['previous'].items()):
        raise ValueError('Prior pins')
    for site in previous,first,last:
        if any(pin(site/k)!=v for k,v in read(DATA.parents[2]/'viewer/src/scene/aerialPins.json').items()):
            raise ValueError('Aerial substitution')
    before=validate(qa/'before',previous,'eastern_pkwy')['controls']
    if not before['initial'].get('text') or any(v!=before['initial'] for v in before.values()):
        raise ValueError('Did not reproduce stale control')
    result={'before':before}
    for area,code in zip(PLAN['areas'],['bk','bx'],strict=True):
        base=qa/code
        final=qa/area
        old=validate(base,first,area)['events']
        new=validate(final,last,area)['events']
        aux=qa/('meter-'+code)
        extra=validate(aux,last,area)['events']
        if set(extra)!={k for k in old if k.endswith(('-image','-all')) or k in ('high','low')}:
            raise ValueError('Short sequence')
        record=result[area]=replay(last,final,area,out/(code+'.csv'))
        initial=replay(first,base,area,out/(code+'-initial.csv'))
        if pin(out/(code+'.csv'))!=pin(out/(code+'-initial.csv')) or record!=initial:
            raise ValueError('Decisions changed')
        draws=record['draws']={}
        for key,e in new.items():
            values=draws[key]=dict(before=int(old[key]['stats'].split('Calls: ')[1]),after=meter(e),
                sameCanvas=e['sha256']==old[key]['sha256'],sameInventory=e['inventory']==old[key]['inventory'])
            if key in extra:
                sample=extra[key]
                values.update(short=meter(sample),shortCanvas=e['sha256']==sample['sha256'],
                              shortInventory=e['inventory']==sample['inventory'])
    (out/'ground.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
