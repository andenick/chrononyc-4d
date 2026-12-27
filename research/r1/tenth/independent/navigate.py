"""Mobile cross-area transitions, next-area anchors and canvas obstruction checks."""
from argparse import ArgumentParser
import json
from pathlib import Path

from harness import SUBJECTS,browser,scene_data,uid,ready,save
from paired import sample
from geometry import SNAPSHOT


def travel(p,url,root,out,report):
    for i,slug in enumerate(SUBJECTS):
        scene,meta=scene_data(root,slug)
        main=uid(scene,SUBJECTS[slug][0])['id']
        if i:
            p.click('nav a[href*="review='+slug+'"]')
        else:
            p.goto(url+slug)
            ready(p)
            assert not p.is_visible('#locator')
            p.click('#open-pair')
        p.wait_for_selector('#review-scene[data-area="'+slug+'"]')
        ready(p)
        s=sample(p)
        assert s['date']==SNAPSHOT and s['year']=='2024' and s['picked']==main
        assert all('pair=1' in a for a in p.locator('nav a').evaluate_all('els=>els.map(a=>a.href)'))
        p.locator('#locator').scroll_into_view_if_needed()
        rows={}
        for el in ['.caption','#review-scene','.tools','#dates','#locator']:
            b=p.locator(el).bounding_box()
            rows[el]=[round(b['y'],2),round(b['y']+b['height'],2)]
        assert rows['.caption'][1]<=rows['#review-scene'][0]<rows['#review-scene'][1]<=rows['.tools'][0]
        assert max(rows['.tools'][1],rows['#dates'][1])<=rows['#locator'][0]
        assert rows['#locator'][1]<=844.01
        meta.update(first=s['picked'],css_y=rows,frame=save(p,out,slug,'transition'))
        # Deliberately leave via a different layer and test mode + link restoration.
        p.select_option('#layer','outline')
        ready(p)
        assert not p.is_visible('#locator')
        assert all('pair=1' not in a for a in p.locator('nav a').evaluate_all('els=>els.map(a=>a.href)'))
        p.click('#open-pair')
        t=sample(p)
        assert t['picked']==main and t['camera']==s['camera']
        meta['reopened']=True
        report['areas'][slug]=meta
        print(slug,rows,flush=True)
        (out/'navigate.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with browser(args.root,args.out,True) as (page,url,report):
        travel(page,url,args.root,args.out,report)
