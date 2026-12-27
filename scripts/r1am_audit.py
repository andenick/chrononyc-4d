"""Reconcile opening, corrected and final browser captures against the private builds."""
import json,hashlib,sys
from pathlib import Path
root,site,pilot,original,atlas,pages,compare=map(Path,sys.argv[1:])
def pin(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def scan(path):
    return {p.relative_to(path).as_posix():pin(p) for p in sorted(path.rglob('*')) if p.is_file()}
def audit():
    index=pin(site/'index.html')
    html=pin(atlas)
    report={'rounds':0,'public':False,'atlas':html,'pages':pin(pages),'viewer':index,'captures':{},'coverage':{}}
    scans=scan(site)
    assert len(scans)==83
    report['assets']=scans
    baseline={'areas':20,'grid':60,'shelf':128,'atlas':122,'routes':6,'arch':6,'facade':12,'eagle':12,
              'oblique':12,'reverse':12,'straight':12,'piers':12,'reader':40}
    baseline.update(pier=68,early=24,retry=12)
    builds={'pilot':scan(pilot),'prior':scan(original)}
    assert all(len(by_path)==452 for by_path in builds.values())
    report.update(builds=builds,compare=pin(compare))
    draft='9f065bec76b9991a0159b05d4801b8376f68e5cccbf29d33ed7340b01f7279be'
    groups=dict(baseline,book=0,pages=210,read=210,compare=18)
    for name,m in [('eastern_pkwy',1),('charlotte_st',2)]:
        groups['dates-'+name]=groups['prior-'+name+'-1034']=5*m
        for w in ('390','1034'):
            groups['focus-'+name+'-'+w]=14*m
    assert {p.parent.name for p in root.glob('*/report.json')}==groups.keys()
    for key,count in groups.items():
        folder=root/key
        name=key
        path=folder/'report.json'
        data=read(path)
        assert not data['errors'],key
        final=key not in ('book','pages') and not key.startswith('prior-')
        if key in ('book','pages','read'):
            assert data['index']==(pin(pages) if final else draft)
            if key=='book':
                assert not data['frames'] and data['passed'] is False
                assert 'TimeoutError' in (root/'book.log').read_text()
            else:
                citations=[t['sha256'] for p in sorted((site/'review/archive').glob('*.json'))
                    for q in read(p)['rows'] for n in q['notes']
                    if n['report'].startswith(('R1AM_','R1AL_')) for t in n['trace']]
                for width in ['320','1280']:
                    assert sorted(citations)==sorted(v['citation'] for k,v in data['frames'].items() if k.startswith(width+'-'))
        elif key in baseline:
            assert data['index']==(html if key=='atlas' else index)
            if key in ('routes','grid','reader','early'):
                assert data['atlas']==html
            if key in ('reader','early'):
                assert sum(map(len,data['checks'].values()))==144
        elif key=='compare':
            assert data['index']==pin(compare)
        else:
            assert data['index']==builds['pilot' if final else 'prior']['index.html']
        if key!='book':
            assert data.get('passed',key=='areas'),key
        if key=='routes':
            assert len(data['links'])==30
        if key=='grid':
            assert sum(r['cells'] for r in data['checks'].values())==1408
        if key=='atlas':
            assert data['offlineAfterLoad']
        files={k+'.jpg':v for k,v in data.get('pages',{}).items()}
        for k,v in data.get('events',{}).items():
            files[k+'.png']=v['sha256']
            if v.get('page'):
                files[k+'.jpg']=v['page']
        for k,v in data.get('items',{}).items():
            files[k]=v['sha256']
        for k,v in data.get('frames',{}).items():
            files[k+'.jpg']=v['sha256']
            if 'canvas' in v:
                files[k+'.png']=v['canvas']
        assert len(files)==count
        assert files=={k:v for k,v in scan(folder).items() if k.endswith(('.png','.jpg'))},name
        report['captures'][name]=dict(report=pin(path),index=data['index'],count=len(files),final=final)
    prior=read(root/'previous.json')['items']
    current=read(root/'areas/report.json')['items']
    assert len(prior)==len(current)==20
    for k,v in current.items():
        assert prior[k]['sha256']==v['sha256']
        for field in ('state','text'):
            expected=prior[k][field]
            assert v[field]==expected,(k,field)
    for path in sorted((site/'review/archive').glob('*.json')):
        data=read(path)
        assert data['public'] is False and pin(path) in (site/'index.html').read_text()
        assert len(data['cards'])==3+3*int(data['area']=='eastern_pkwy')
        if data['area']=='eastern_pkwy':
            assert scans[data['pier']['path']]==data['pier']['sha256']
        rows=data['rows']
        area=data['area']
        assert area==path.stem and len(rows)==120 and all(q['status']=='open' for q in rows)
        notes=[n for q in rows for n in q['notes']]
        for card in data['cards']:
            assert scans[card['path']]==card['sha256']
            expected=sum(any(t['sha256'] in card['witnesses'] for t in n.get('trace',[])) for n in notes)
            assert expected and all(read(root/'routes/report.json')['links'][w+'-'+card['key']]==expected for w in ('1280','320'))
        report['coverage'][area]=dict(open=len(rows),referenced=sum(bool(q['notes']) for q in rows),
            scopes={k:sum(n['scope']==k for n in notes) for k in data['scopes']},notes=len(notes),direct=sum(bool(n.get('trace')) for n in notes),
            citations=sum(len(n.get('trace',[])) for n in notes))
    assert [sum(x[k] for x in report['coverage'].values()) for k in ('open','referenced','notes','direct','citations')]==[480,313,634,515,673]
    report['register']=scan(root/'registry')
    return report

if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
