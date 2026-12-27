"""Score the planned summer population and all isolated wrong-date declarations."""
import csv
import sys
from pathlib import Path
import numpy as np
from qa_r1aj_day import PLAN,DATA,RUNS
from r1ai_surface import check_draw
from r1ah_light import camera,pin,read,measure,sources,project,YEARS,score

SUN=[0.,0.9502569437026978,0.31146714091300964]
RAIN=.10000000149011612


def replay(full,root,previous,out):
    report=read(root/'report.json')
    build=read(DATA/'build.json')
    if (report['errors'] or not report['passed'] or report['index']!=build['index.html']
            or any(pin(full/name)!=value for name,value in build.items())):
        raise ValueError('Bad capture or wrong build')
    for name,h in PLAN['prior'].items():
        if pin(DATA.parent/'thirtyfifth'/name)!=h:
            raise ValueError(name)
    if pin(previous)!=read(DATA.parent/'thirtyfifth/verification.json')['captures']['probe']['report']:
        raise ValueError('Prior camera receipt')
    pins=read(DATA.parents[2]/'viewer/src/scene/aerialPins.json')
    if any(pin(full/key)!=h for key,h in pins.items()):
        raise ValueError('Unrecognized aerials')
    ev=report['events']
    modes=PLAN['modes']
    if set(ev)!={k+'-'+m for k in RUNS for m in modes}:
        raise ValueError('Incomplete conditions')
    ref=ev['reserve-all']
    if any(camera(e)==camera(ref) for e in read(previous)['events'].values()):
        raise ValueError('Previous view')
    groups={}
    for group in RUNS:
        for mode in modes:
            item=ev[group+'-'+mode]
            check_draw(mode,item,normal=0)
            if (camera(item)!=camera(ref) or item['inventory']!=ref['inventory'] or
                    item['weather']!=ref['weather'] or not item['weather'].startswith('2026-07-07') or
                    (mode=='tag' and item['sha256']!=ev['reserve-tag']['sha256'])):
                raise ValueError((group,mode))
        groups[group]=measure(full,root,ev,group,runs=RUNS,passes=modes,
                              levels=dict.fromkeys(modes,0),sun=SUN,rain=RAIN)
    return compare(full,groups,ref,out)


def compare(full,groups,ref,out):
    interior=np.logical_and.reduce([g['interior'] for g in groups.values()])
    whole=np.ones_like(interior)
    u,v,_,_=project(full,ref['area'],ref)
    controls={year:sources(full,ref['area'],u,v,year) for year in YEARS}
    rows=[]
    for g in groups.values():
        year=g['year']
        def test(frame,mode,name,mask,claim):
            metrics=score(frame,controls[claim],mask)
            vec=np.corrcoef(np.array([frame,*controls[claim]])[:,mask])[0,1:]
            if not np.isfinite(vec).all():
                raise ValueError('Nonfinite score')
            labels=['selected','flip','east','west','south','north']+[str(y) for y in YEARS if y!=claim]
            rival=1+int(np.argmax(vec[1:]))
            rows.append(dict(actual=year,claim=claim,mode=mode,population=name,
                             expected=year==claim,agrees=metrics['passed']==(year==claim),
                             rival=labels[rival],gap=round(float(vec[0]-vec[rival]),8),**metrics))
        for mode,frame in g['frames'].items():
            test(frame,mode,'whole',whole,year)
            test(frame,mode,'interior',interior,year)
        for wrong in YEARS:
            if year!=wrong:
                test(g['frames']['image'],'image','whole',whole,wrong)
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'decisions,',sum(not r['agrees'] for r in rows),'failed expectations')
    return all(r['agrees'] for r in rows)


if __name__=='__main__':
    if not replay(*map(Path,sys.argv[1:])):
        raise SystemExit(1)
