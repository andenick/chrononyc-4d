"""R1H compact baseline. Capture adverse clicks without treating them as acceptable behavior."""
from argparse import ArgumentParser
import json
from pathlib import Path
import numpy as np

from harness import BX,BK,MN,QN,SUBJECTS,browser,scene_data,uid,footprint,click,save,ready,change,choose,state


def project(p,scene,xyz,mode):
    x,y,x1,y1=scene['box']
    width,height=p.locator('#review-scene').evaluate('el=>[el.clientWidth,el.clientHeight]')
    span=max((x1-x)/width,(y1-y)/height)*1.06
    offset=np.array([420.,-940.,890.]) if mode=='mass' else np.array([0.,-.001,1400.])
    look=offset/np.linalg.norm(offset)
    right=np.cross([0,0,1],look)
    right/=np.linalg.norm(right)
    up=np.cross(look,right)
    q=np.array(xyz)-[(x+x1)/2,(y+y1)/2,0]
    return [.5+q@right/(width*span),.5-q@up/(height*span)]


def test(p,url,root,out,slug):
    scene,report=scene_data(root,slug)
    p.goto(url+slug)
    ready(p)
    rows=[uid(scene,k) for k in SUBJECTS[slug]]
    picks=[]
    for mode in ('outline','mass'):
        p.select_option('#layer',mode)
        ready(p)
        p.click('#reset')
        ready(p)
        for r in rows:
            pt=footprint(r).representative_point()
            xyz=[pt.x,pt.y,(r.get('height',0) if mode=='mass' else 0)+.08]
            if slug==BK:
                xyz=[-127.75,-57.5,17.08 if mode=='mass' else .08]
            before=state(p)
            assert before['id']!=r['id']
            screen=click(p,'#review-scene', project(p,scene,xyz,mode))
            after=state(p)
            hit=dict(want=r['id'],mode=mode,xyz=xyz,screen=screen,got=after['id'],
                     visible=after['selection'],caption=after['caption'])
            picks.append(hit)
            if r==rows[-1]:
                hit['frame']=save(p,out,slug,'hit-'+mode)
                # Ray deliberately just outside the data envelope on the left or right.
                # At plan fit the longer letterbox axis is horizontal on this viewport.
                screen=click(p,'#review-scene',[.012,.52])
                missed=state(p)
                hit['blank']=dict(screen=screen,id=missed['id'],selection=missed['selection'])
                if missed['id']:
                    hit['blank']['frame']=save(p,out,slug,'stale-'+mode)
            p.select_option('#choices',index=0)
            ready(p)
    report['picks']=picks
    print(slug,[(r['want'],r['got'],r.get('blank',{}).get('id')) for r in picks],flush=True)
    r=rows[0]
    if slug==BX:
        r=uid(scene,'bldg_bx_charlotte_1565_ranch_1985')
    choose(p,r)
    dates={BX:['1980-09-01','1984-02-29','1984-03-01','1985-01-01'],
           BK:['1891-12-31','1892-01-01','1892-10-21','1898-01-01'],
           MN:['1934-07-01','2025-12-31','2026-01-01','2026-12-26'],
           QN:['1924-07-01','1924-12-31','1925-01-01']}[slug]
    if slug==BX:
        p.check('#held')
        ready(p)
    temporal=[]
    for day in dates:
        change(p,day)
        z=state(p)
        if day in ('1984-02-29','1892-01-01','2026-01-01','1924-07-01'):
            z['frame']=save(p,out,slug,day)
        temporal.append(z)
    report['dates']=temporal
    if report['damaged']:
        p.select_option('#layer','audit')
        ready(p)
        p.click('#damaged')
        report['damage_example']=state(p)
        assert report['damage_example']['id'] in scene['masks']['1924']['affected']
        report['damage_example']['frame']=save(p,out,slug,'gap')
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with browser(args.root,args.out) as (page,url,report):
        for slug in SUBJECTS:
            report['areas'][slug]=test(page,url,args.root,args.out,slug)
            (args.out/'baseline.json').write_text(json.dumps(report,indent=2)+'\n')
