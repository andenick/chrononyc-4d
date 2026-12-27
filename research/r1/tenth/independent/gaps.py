"""Independently test mask clipping, selected-record disclosure and year separation."""
from argparse import ArgumentParser
import json
from pathlib import Path

from shapely import union_all
from shapely.geometry import Polygon,box,Point
from harness import BX,BK,MN,QN,SUBJECTS,browser,scene_data,ready,choose,save
from paired import sample,plane,selection
from geometry import usable,SNAPSHOT


def test(p,url,root,out,slug):
    scene,report=scene_data(root,slug)
    p.goto(url+slug+'&pair=1')
    p.wait_for_selector('#locator[data-frame]')
    ready(p)
    items=[]
    for y,mask in scene['masks'].items():
        region=union_all([Polygon(ring) for ring in mask['rings']])
        rows=[r for r in scene['records'] if usable(r) and r['id'] in mask['affected']]
        # Target the greatest overlap at the center of a band, well away from edges.
        row=max(rows,key=lambda r:region.intersection(plane(r)).area/plane(r).area)
        p.click('[data-year="'+y+'"]')
        ready(p)
        choose(p,row)
        s=sample(p)
        f=s['frame']
        x,t,w=f['cx'],f['cy'],f['width']
        clip=box(x-w/2,t-w/3,x+w/2,t+w/3)
        hit=clip.intersection(region)
        assert s['date']==SNAPSHOT and s['year']==y and (hit.area>1 if slug!=BK else clip.distance(region)>7)
        record=p.inner_text('#record')
        key=p.inner_text('#pair-key')
        assert row['id'] in record and 'damaged' in record.lower()
        item=dict(year=y,area_m2=round(hit.area,3),
                  record_area_m2=round(region.intersection(plane(row)).area,3),
                  separation_m=round(clip.distance(region),3),key=key,record=record,
                  off_frame_vertices=all(not clip.covers(Point(a))
                     for ring in mask['rings'] for a in ring),**selection(s))
        p.locator('#locator').scroll_into_view_if_needed()
        item['evidence']=save(p,out,slug,'band-'+y)
        p.check('#base-only')
        s=sample(p)
        assert s['frame']['only'] and not s['frame']['ids']
        p.uncheck('#base-only')
        s=sample(p)
        assert not s['frame']['only'] and s['picked']==row['id']
        p.click('[data-year="2024"]')
        s=sample(p)
        assert 'damaged' not in p.inner_text('#record').lower() and s['picked']==row['id']
        assert 'pink' not in p.inner_text('#pair-key').lower()
        item['warning_matches']=('pink' in key.lower())==(hit.area>0)
        items.append(item)
    p.click('[data-year="1947"]')
    s=sample(p)
    assert s['date']==SNAPSHOT and s['year']=='1947'
    p.click('#match-year')
    s=sample(p)
    assert s['date']==('1941-07-01' if slug in (BX,QN) else '1940-07-01')
    print(slug,[(r['year'],r['off_frame_vertices'],r['warning_matches']) for r in items],flush=True)
    return dict(**report,trials=items,edition=s['year'],source_date=s['date'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with browser(args.root,args.out) as (page,url,report):
        for slug in SUBJECTS:
            report['areas'][slug]=test(page,url,args.root,args.out,slug)
            (args.out/'gaps.json').write_text(json.dumps(report,indent=2)+'\n')
