"""Reconcile opening, corrected and final browser captures against the private builds."""
import json,hashlib,sys
from pathlib import Path
def pin(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def scan(path):
    return {p.relative_to(path).as_posix():pin(p) for p in sorted(path.rglob('*')) if p.is_file()}
def audit(root,apps,atlas,pages,corners,inquiries):
    site=apps/"viewer"
    index=pin(site/'index.html')
    html=pin(atlas)
    report={'rounds':0,'public':False,'atlas':html,'pages':pin(pages),'viewer':index,'captures':{},'coverage':{}}
    scans=scan(site)
    assert len(scans)==83
    report['assets']=scans
    previous=read(Path(__file__).resolve().parents[1]/'research/r1/thirtyninth/verification.json')
    assert scan(apps/'old/viewer')==previous['assets']
    assert pin(root/'previous.json')==previous['captures']['areas']['report']
    builds={k:scan(apps/f) for k,f in [('before','old/pilot'),('after','fit/pilot'),('final','pilot')]}
    assert builds['before']==previous['builds']['pilot']
    assert all(len(files)==452 for files in builds.values())
    report.update(builds=builds,corners=pin(corners),inquiries=pin(inquiries))
    baseline=dict(areas=20,grid=60,atlas=122,routes=6,early=24,reader=40)
    groups=dict(baseline,read=282,book=282,source=282,fault=14,challenge=14,guard=14,corners=40,inquiries=10)
    groups['file-restricted']=0
    drafts={'read':'586d4f2e11f38e6a3a81f5f439139f0477ed2c9104a35c1af35ff8933ca2fd2e',
            'book':'12bfcead6db9e71407226eb0e161620969322873aa0562643df0707e326f6ccf',
            'source':pin(pages)}
    for area,n in [('eastern_pkwy',1),('charlotte_st',2)]:
        for stage in builds:
            groups[stage+'-'+area]=(37 if stage=='final' else 41)*n
    assert sum(groups.values())==1567
    citations=[t['sha256'] for p in sorted((site/'review/archive').glob('*.json'))
               for q in read(p)['rows'] for n in q['notes']
               if n['report'].startswith(('R1AN_','R1AM_','R1AL_')) for t in n['trace']]
    assert len(citations)==141
    assert {p.parent.name for p in root.glob('*/report.json')}==groups.keys()
    for key,count in groups.items():
        folder=root/key
        name=key
        path=folder/'report.json'
        data=read(path)
        assert not data['errors'],key
        stage=key.split('-')[0]
        final=stage not in ('before','after') and key not in ('book','read','fault','challenge','file-restricted')
        if key in drafts:
            assert data['index']==drafts[key]
            for width in ['320','1280']:
                assert sorted(citations)==sorted(v['citation'] for k,v in data['frames'].items() if k.startswith(width+'-'))
        elif key in ('fault','challenge','guard'):
            assert data['index']==drafts[dict(fault='read',challenge='book',guard='source')[key]]
        elif key=='file-restricted':
            assert data['index']==drafts['read'] and not data['passed']
            assert 'ERR_BLOCKED_BY_ADMINISTRATOR' in (root/'file-restricted.log').read_text()
        elif key=='inquiries':
            assert data['index']==pin(inquiries) and data['checks']=={'320':80,'1280':80}
        elif key=='corners':
            assert data['index']==pin(corners)
        elif stage in builds:
            assert data['index']==builds[stage]['index.html']
        elif key in baseline:
            assert data['index']==(html if key=='atlas' else index)
            if key in ('routes','grid','reader','early'):
                assert data['atlas']==html
            if key in ('reader','early'):
                assert sum(map(len,data['checks'].values()))==144
        else:
            raise ValueError(key)
        if key!='file-restricted':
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
    assert [sum(x[k] for x in report['coverage'].values()) for k in ('open','referenced','notes','direct','citations')]==[480,313,655,536,709]
    report['register']=scan(root/'registry')
    return report

if __name__=='__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=2))
