"""Reconcile the source reader and four-area studies with pilot transfer tests."""
from collections import Counter
from pathlib import Path
import json
import sys
from r1an_audit import pin,scan,read
from r1ap_map import measure,canvas,Image,np

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'research/r1/fortyfirst/verification.json'


def audit(q,apps,atlas,book):
    old=read(OLD)
    assert scan(apps/'old/viewer')==old['assets']
    assert scan(apps/'old/pilot')==old['builds']['pilot']
    current=scan(apps/'viewer')
    draft=scan(apps/'draft/pilot')
    pilot=scan(apps/'pilot')
    assert len(current)==83 and len(draft)==len(pilot)==452
    changes={name:[k for k,v in tree.items() if before.get(k)!=v] for name,tree,before in
            [('viewer',current,old['assets']),('pilot',pilot,old['builds']['pilot'])]}
    assert len(changes['viewer'])==5
    assert all(k=='index.html' or k.startswith('assets/') for k in changes['pilot'])
    citations=Counter()
    coverage={}
    for path in sorted((apps/'viewer/review/archive').glob('*.json')):
        catalog=read(path)
        assert catalog['public'] is False and catalog['area']==path.stem
        rows=catalog['rows']
        assert len(rows)==120 and all(r['status']=='open' for r in rows)
        notes=[n for r in rows for n in r['notes']]
        recent=[n for n in notes if n['report'].startswith(('R1AO_','R1AP_'))]
        citations.update(t['sha256'] for n in recent for t in n['trace'])
        coverage[path.stem]=dict(referenced=sum(bool(r['notes']) for r in rows),
           early=sum(bool(r['notes']) for r in rows if r['id'][4:6]<='03'),
           observations=len(notes),new=sum(n['report'].startswith('R1AP_') for n in recent),
           cited=sum('trace' in n for n in notes),links=sum(len(n.get('trace',[])) for n in notes))
    assert len(citations)==62 and sum(citations.values())==105
    groups=dict(areas=20,grid=60,atlas=122,routes=6,early=24,reader=40,book=138,search=276,
                before=8,desktop=22,phone=26,wide=32,narrow=28)
    assert {str(path.parent.relative_to(q)) for path in q.rglob('report.json')}==groups.keys()
    report=dict(assets=current,builds=dict(pilot=pilot,draft=draft),atlas=pin(atlas),pages=pin(book),
                captures={},scores={},changes=changes,coverage=coverage,accepted_rounds=0,public=False)
    seen=set()
    for name,count in groups.items():
        folder=q/name
        path=folder/'report.json'
        d=read(path)
        failed=name in ('desktop','book','before')
        assert d.get('passed',name=='areas')==(not failed),name
        if name=='before':
            assert d['index']==old['builds']['pilot']['index.html']
            assert len(d['errors'])==1 and 'JSON' in d['errors'][0]
            with Image.open(folder/'near.png') as a, Image.open(folder/'initial.png') as b:
                assert np.array_equal(canvas(np.asarray(a)),canvas(np.asarray(b)))
        else:
            assert not d['errors']
        if name=='atlas':
            assert d['index']==pin(atlas) and d['offlineAfterLoad']
        elif name in ('book','search'):
            assert d['index']==pin(book)
            widths=('320',) if name=='book' else ('320','1280')
            for part,n in [('notices',9),('views',20),('search',4)]:
                assert len(d[part])==len(widths)*n
            for width in widths:
                assert Counter(v['citation'] for k,v in d['frames'].items() if k.startswith(width+'-'))==citations
            if name=='book':assert 'AttributeError' in (q/'book.log').read_text()
        elif name in ('desktop','phone'):
            assert d['index']==draft['index.html']
            if name=='desktop':
                assert not d['events']['arch']['picked'] and d['events']['arch']['expected']
        elif name in ('narrow','wide'):
            report['scores'][name]=measure(apps/'pilot',folder)
        elif name!='before':
            assert d['index']==current['index.html']
            if 'atlas' in d:assert d['atlas']==pin(atlas)
            if name=='grid':assert sum(r['cells'] for r in d['checks'].values())==1408
            if name=='routes':assert len(d['links'])==30
        files={k+'.jpg':v for group in ('pages','notices','views','search') for k,v in d.get(group,{}).items()}
        for k,v in d.get('events',{}).items():
            files[k+'.png']=v['sha256']
        for k,v in d.get('items',{}).items():files[k]=v['sha256']
        for k,v in d.get('frames',{}).items():files[k+'.jpg']=v['sha256']
        assert len(files)==count and files=={k:v for k,v in scan(folder).items() if k.endswith(('.jpg','.png'))},name
        seen.update('QA/'+name+'/'+k for k in files)
        report['captures'][name]=dict(count=count,errors=len(d['errors']),passed=not failed,report=pin(path))
    assert len(seen)==802 and sorted(seen)==sorted((q/'order.txt').read_text().splitlines())
    assert all(v['sha256']==read(q/'previous.json')['items'][k]['sha256']
               for k,v in read(q/'areas/report.json')['items'].items())
    return report


if __name__=='__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=1))
