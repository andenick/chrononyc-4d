"""Reconcile all R1AO images, including the two failed probes and first notice failure."""
from collections import Counter
from pathlib import Path
import json
import sys
from r1an_audit import pin,scan,read
from r1ao_return import evaluate

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'research/r1/fortieth/verification.json'


def audit(q,apps,atlas,book):
    old=read(OLD)
    assert scan(apps/'old/viewer')==old['assets']
    assert scan(apps/'old/pilot')==old['builds']['final']
    current=scan(apps/'viewer')
    draft=scan(apps/'draft/viewer')
    pilot=scan(apps/'pilot')
    assert len(current)==len(draft)==83 and len(pilot)==452
    assert sum(h!=current.get(k) for k,h in old['assets'].items())==5
    assert sum(h!=pilot.get(k) for k,h in old['builds']['final'].items())<=6
    changes={n:[k for k,v in tree.items() if old[group].get(k)!=v] for n,tree,group in
             [('viewer',current,'assets'),('draft',draft,'assets')]}
    changes['pilot']=[k for k,v in pilot.items() if old['builds']['final'].get(k)!=v]
    citations=Counter()
    coverage={}
    for path in sorted((apps/'viewer/review/archive').glob('*.json')):
        catalog=read(path)
        assert catalog['public'] is False and catalog['area']==path.stem
        rows=catalog['rows']
        assert len(rows)==120 and all(r['status']=='open' for r in rows)
        notes=[n for r in rows for n in r['notes']]
        recent=[n for n in notes if n['report'].startswith('R1AO_')]
        citations.update(t['sha256'] for n in recent for t in n['trace'])
        coverage[path.stem]=dict(referenced=sum(bool(r['notes']) for r in rows),
           early=sum(bool(r['notes']) for r in rows if r['id'][4:6]<='03'),
           observations=len(notes),new=len(recent),cited=sum('trace' in n for n in notes),
           links=sum(len(n.get('trace',[])) for n in notes))
    assert len(citations)==30 and sum(citations.values())==53
    baseline=dict(areas=20,grid=60,atlas=122,routes=6,early=24,reader=40)
    groups=dict(baseline,book=152,plain=3)
    groups.update({'draft/'+k:v for k,v in dict(baseline,book=11).items()})
    for a,n in [('charlotte_st',60),('eastern_pkwy',27)]:
        groups['trial-'+a]=2
        groups['check-'+a]=n
    assert {str(path.parent.relative_to(q)) for path in q.rglob('report.json')}==groups.keys()
    report=dict(assets=current,draft=draft,builds=dict(pilot=pilot),atlas=pin(atlas),pages=pin(book),
                captures={},scores={},changes=changes,coverage=coverage,accepted_rounds=0,public=False)
    seen=set()
    for name,count in groups.items():
        folder=q/name
        d=read(folder/'report.json')
        first=name.startswith('draft/')
        tag=folder.name
        failed=name.startswith('trial-') or name=='draft/book'
        assert d.get('passed',tag=='areas')== (not failed),name
        if name.startswith('trial-'):
            assert len(d['errors'])==1 and 'version' in d['errors'][0]
        else:
            assert not d['errors']
        screen='a8dd074c21d07fce5fec4ab795db0c3c38863b8b72d5ca85f8f00cbc1c1f91c2' if first else pin(atlas)
        if tag=='atlas':
            assert d['index']==screen and d['offlineAfterLoad']
        elif tag=='book':
            if first:
                assert d['index']=='0b2585ad232a4d085f2473493ae79d70ec532f07f5e6c5251c4ec9230695d171'
                assert 'AssertionError' in (q/'draft/book.log').read_text()
            else:
                assert d['index']==pin(book) and len(d['notices'])==6 and len(d['views'])==40
                for width in ('320','1280'):
                    assert Counter(v['citation'] for k,v in d['frames'].items() if k.startswith(width+'-'))==citations
        elif tag in baseline:
            assert d['index']==(draft if first else current)['index.html']
            if 'atlas' in d:assert d['atlas']==screen
            if tag=='grid':assert sum(r['cells'] for r in d['checks'].values())==1408
            if tag=='routes':assert len(d['links'])==30
        else:
            assert d['index']==pilot['index.html']
            if tag.startswith('check-'):
                scores=evaluate(apps/'pilot',folder,read(q/'selection.json'))
                assert scores==read(folder/'scores.json')
                report['scores'].update(scores)
            elif tag=='plain':
                assert d['selected']==dict(base='',selected='bldg_bx_b2966_2010281',clear='')
                assert d['restoredMax']==0 and d['selectedMax']>40
        files={k+'.jpg':v for group in ('pages','notices','views') for k,v in d.get(group,{}).items()}
        for k,v in d.get('events',{}).items():
            files[k+'.png']=v['sha256']
            if 'page' in v:files[k+'.jpg']=v['page']
        for k,v in d.get('items',{}).items():files[k]=v['sha256']
        for k,v in d.get('frames',{}).items():files[k+'.jpg']=v['sha256']
        assert len(files)==count and files=={k:v for k,v in scan(folder).items() if k.endswith(('.jpg','.png'))},name
        seen.update('QA/'+name+'/'+k for k in files)
        report['captures'][name]=dict(count=count,errors=len(d['errors']),passed=not failed,report=pin(folder/'report.json'))
    assert len(seen)==801 and sorted(seen)==sorted((q/'order.txt').read_text().splitlines())
    for name in ('areas','draft/areas'):
        assert all(v['sha256']==read(q/'previous.json')['items'][k]['sha256']
                   for k,v in read(q/name/'report.json')['items'].items())
    return report


if __name__=='__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=1))
