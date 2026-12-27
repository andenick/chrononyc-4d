"""Four anchor smoke checks for the count-label revision after the full suite."""
from argparse import ArgumentParser
from pathlib import Path
import json

from harness import BX,BK,MN,QN,SUBJECTS,browser,scene_data,uid,ready,save,change
from paired import sample


def test(p,url,root,out,slug):
    scene,meta=scene_data(root,slug)
    reference=json.loads(Path(__file__).with_name('desktop.json').read_bytes())
    assert meta['scene']==reference['areas'][slug]['scene']
    p.goto(url+slug+'&pair=1')
    p.wait_for_selector('#locator[data-frame]')
    ready(p)
    dates={BX:['1985-12-31','1986-01-01'],BK:['1892-10-20','1892-10-21'],
           MN:['2026-12-25','2026-12-26'],QN:['1924-12-31','1925-01-01']}
    meta['trials']=[]
    for i,date in enumerate(dates[slug]):
        change(p,date)
        s=sample(p)
        assert s['picked']==uid(scene,SUBJECTS[slug][0])['id']
        assert s['frame']['included']==bool(i)
        total=p.inner_text('#pair-total')
        n=int(total.split()[0])
        assert total==f'{n} model{"s" if n!=1 else ""} in scene'
        if slug==BK:
            assert n==i and s['frame']['phase']==(1892 if i else None)
        meta['trials'].append(dict(date=date,id=s['picked'],included=bool(i),caption=s['info'],count=total))
    meta['frame']=save(p,out,slug,'count')
    print(slug,total,flush=True)
    return meta


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with browser(args.root,args.out) as (page,url,report):
        for slug in SUBJECTS:
            report['areas'][slug]=test(page,url,args.root,args.out,slug)
            (args.out/'wording.json').write_text(json.dumps(report,indent=2)+'\n')
