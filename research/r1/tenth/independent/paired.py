"""Check exact paired picks against an independent triangle scene. Use private files only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import math
import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely import union_all

from harness import BX,BK,MN,QN,SUBJECTS,browser,scene_data,uid,footprint,click,save,ready,change
from geometry import Camera,Geometry,SNAPSHOT,plinth,usable

DATES={
    BX: [('1984-02-29',''),('1985-11-21',''),('1985-12-31',''),('1986-01-01','1')],
    BK: [('1892-10-20',''),('1892-10-21','1'),('1898-01-01',''),('1898-12-30',''),
         ('1898-12-31','1'),('1899-01-01','1'),('1900-05-01',''),('1900-12-31','1'),
         ('1901-12-30',''),('1901-12-31','1')],
    MN: [('1931-01-01',''),('1936-12-31',''),('2026-01-01',''),('2026-12-25',''),('2026-12-27','')],
    QN: [('1900-12-31',''),('1910-12-31','2'),('1911-01-01','245'),('1924-12-31','245'),
         ('1925-01-01','1245'),('1928-12-31','1245'),('1929-01-01','12345')]}


def sample(p):
    ready(p)
    s=p.evaluate("""()=>{let q=id=>document.getElementById(id),m=q('locator'),c=q('review-scene');
    return {frame:JSON.parse(m.dataset.frame),camera:JSON.parse(c.dataset.camera),
      choice:q('choices').value,picked:c.dataset.selectedId,state:c.dataset.selection,
      year:c.dataset.displayedYear,date:q('study-date').value,info:q('pair-pick').textContent,
      present:q('pair-pick').dataset.present,draws:Number(c.dataset.draws),
      mobile:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth}}""")
    f=s['frame']
    assert s['choice']==s['picked']==f['selected'],s
    assert str(f['year'])==s['year'] and f['date']==s['date']
    assert f['included']==(s['present']=='true') and not f['accepted']
    assert not f['missing'] and f['photo'] and 0<s['draws']<250 and s['overflow']<=0
    return s


def plane(r):
    if r['id']=='6rrm-vxj9-1676-0':
        low=next(plinth(r['point']))
        return Polygon(low.reshape(-1,3)[:,:2]).convex_hull
    return footprint(r)


def mapxy(f,x,y):
    return [.5+(x-f['cx'])/f['width'],.5-1.5*(y-f['cy'])/f['width']]


def selection(s):
    return dict(id=s['picked'],present=s['frame']['included'],label=s['info'])


def test(p,url,root,out,slug,mobile):
    scene,report=scene_data(root,slug)
    subjects=['4008898','4009053','4008438','4430932','4430931'] if slug==QN else SUBJECTS[slug]
    rows=[uid(scene,k) for k in subjects]
    p.goto(url+slug+'&pair=1')
    p.wait_for_selector('#locator[data-frame]')
    ready(p)
    if p.input_value('#study-date')!=SNAPSHOT:
        change(p,SNAPSHOT)
    p.click('#pair-home')
    start=sample(p)
    f=start['frame']
    cx,cy,w=f['cx'],f['cy'],f['width']
    domain=box(cx-w/2,cy-w/3,cx+w/2,cy+w/3)
    polygons={r['id']:plane(r) for r in scene['records'] if usable(r)}
    inside={k for k,v in polygons.items() if v.intersects(domain)}
    extra=set(f['ids'])-inside
    assert not inside.difference(f['ids']),inside.difference(f['ids'])
    report['initial']=dict(camera=start['camera'],center=[cx,cy],width=w,visible=len(inside),
                           bbox_only=sorted(extra),selection=selection(start))
    cam=Camera(start['camera'])
    geom=Geometry(root,scene)
    report['triangles']=len(geom.tris)
    masks={year:bool(domain.intersects(union_all([Polygon(a) for a in m['rings']])))
           for year,m in scene['masks'].items()}
    report['mask_touch_home']=masks
    report['picks']=[]
    def cast(kind,xy,want,tag):
        sel='#locator' if kind=='plan' else '#review-scene'
        before=sample(p)
        assert before['picked']!=want,(slug,tag,'preselected',want)
        if kind=='plan':
            q=Point(cx+(xy[0]-.5)*w,cy+(.5-xy[1])*w/1.5)
            ids=[k for k in inside if polygons[k].covers(q)]
            assert ids==([want] if want else []),(ids,want)
            point=list(q.coords[0])
        else:
            hits=geom.hits(cam,xy)
            assert (hits[0][0] if hits else '')==want,(tag,hits[:2],want)
            point=hits[0][1].tolist() if hits else None
            if point:
                assert math.dist(cam.screen(point),xy)<1e-6
        screen=click(p,sel,xy,mobile)
        after=sample(p)
        assert after['camera']==start['camera'],(tag,'camera moved')
        assert after['picked']==want and after['frame']['included']==bool(want),(slug,tag,want,selection(after))
        report['picks'].append(dict(test=tag,view=kind,xy=screen,point=point,**selection(after)))
    # A fixed probe at the street center, plaza or known open strip.
    blank={BX:(34,-91),BK:(-118,-38),MN:(-17,-51),QN:(0,0)}[slug]
    candidates=[blank]+[(cx+w*i,cy+w*j) for i in (0,-.15,.15,-.25,.25) for j in (0,-.12,.12)]
    blank=next(q for q in candidates if min(polygons[k].distance(Point(q)) for k in inside)>1)
    mblank=mapxy(f,*blank)
    if start['picked']:
        cast('plan',mblank,'','clear initial selection')
    empty=next(q for q in ([.5,.5],[.28,.45],[.55,.55],[.62,.4],[.35,.63],[.68,.52],[.18,.53],
                           [.73,.63],[.2,.6],[.4,.4],[.5,.35]) if not geom.hits(cam,q))
    for key,r in zip(subjects,rows):
        pt=plane(r).representative_point()
        xx,yy=pt.x,pt.y
        cast('plan',mapxy(f,xx,yy),r['id'],key+' footprint')
        if key==subjects[0]:
            report['plan_frame']=save(p,out,slug,'map')
        cast('3d',empty,'',key+' empty ray')
        z=3.9624 if slug==MN else r['height']
        if slug==BK:
            xx,yy,z=-127.7,-57.6,13.
        cast('3d',cam.screen([xx,yy,z+.08]),r['id'],key+' surface')
        if key==subjects[0]:
            report['scene_frame']=save(p,out,slug,'surface')
        cast('plan',mblank,'',key+' empty plan')
    if slug==BK:
        cast('plan',mapxy(f,cx,cy),rows[0]['id'],'bridge footprint')
        cast('3d',cam.screen([cx,cy,5.]),'','through opening')
    elif slug==MN:
        # Test inside the plinth versus just outside its narrow side but inside the old disk.
        cast('plan',mapxy(f,cx,cy),rows[0]['id'],'plinth center')
        a=math.radians(28)
        cast('plan',mapxy(f,cx+2.45*math.cos(a),cy-2.45*math.sin(a)),'','outside plinth')
    print(slug,'spatial OK',len(report['picks']),flush=True)
    p.click('[data-subject="'+subjects[0]+'"]')
    dates=[]
    # With the image fixed, try to pick now-excluded geometry at the same
    # two world coordinates which succeeded at the snapshot. A stale triangle index
    # or stale Path2D can survive a correct-looking picker label.
    probes=[q for q in report['picks'] if q['test'] in
            (subjects[0]+' footprint',subjects[0]+' surface')]
    assert len(probes)==2
    report['withdrawn_clicks']=[]
    trials=DATES[slug]
    if mobile:
        trials=trials[:1]
    for day,expected in trials+[(SNAPSHOT,''.join(str(i+1) for i in range(len(rows))))]:
        change(p,day)
        s=sample(p)
        frame=s['frame']
        visible=''.join(str(i+1) for i,r in enumerate(rows) if r['id'] in frame['ids'])
        assert visible==expected and frame['included']==('1' in visible),(day,expected,visible,selection(s))
        assert s['picked']==rows[0]['id'] and s['year']==start['year']
        if slug==BK:
            expected_phase=max((year for year in (1892,1898,1900,1901) if year<=int(day[:4])),default=None) if visible else None
            assert frame.get('phase')==expected_phase
        dates.append(dict(day=day,visible=visible,phase=frame.get('phase'),**selection(s)))
        if day==trials[0][0]:
            report['withheld_frame']=save(p,out,slug,'withheld')
            for probe in probes:
                s=sample(p)
                assert s['picked']==rows[0]['id'] and not s['frame']['included']
                for key in ('target','quaternion','xyz'):
                    assert np.allclose(s['camera'][key],start['camera'][key],rtol=0,atol=1e-6)
                if probe['view']=='plan':
                    uv=mapxy(s['frame'],*probe['point'])
                    selector='#locator'
                else:
                    # A wrapped caption changes canvas height, hence projection.
                    uv=Camera(s['camera']).screen(probe['point'])
                    selector='#review-scene'
                xy=click(p,selector,uv,mobile)
                after=sample(p)
                assert (mobile or xy==probe['xy']) and not after['picked'],(day,probe,xy,selection(after))
                report['withdrawn_clicks'].append(dict(day=day,xy=xy,view=probe['view'],**selection(after)))
                p.click('[data-subject="'+subjects[0]+'"]')
    report['dates']=dates
    p.click('#closer')
    assert sample(p)['camera']!=start['camera']
    p.click('#pair-home')
    assert sample(p)['camera']==start['camera']
    p.click('#close-pair')
    ready(p)
    assert not p.is_visible('#locator')
    p.click('#open-pair')
    sample(p)
    report['reset_and_reopen']=True
    print(slug,'dates and reset OK',flush=True)
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('slugs',nargs='*')
    parser.add_argument('--mobile',action='store_true')
    args=parser.parse_args()
    with browser(args.root,args.out,args.mobile) as (page,url,report):
        for slug in args.slugs or SUBJECTS:
            report['areas'][slug]=test(page,url,args.root,args.out,slug,args.mobile)
            (args.out/'paired.json').write_text(json.dumps(report,indent=2)+'\n')
