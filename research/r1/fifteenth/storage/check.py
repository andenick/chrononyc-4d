"""Numerical gate on saved delivery experiments. Never approves a public release."""
import json,sys
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
digest=sha256((HERE/'design.json').read_bytes()).hexdigest()
assert digest=='ffb5bca9803a19ee0dd20cb2fc715fcfb269ce7b728f92c39793ee349fb907b3'
read=lambda file:json.loads(file.read_bytes())
design=read(HERE/'design.json')
limit=design['limits']['aggregate']
active=design['limits']['active']


def check(source):
    replay=source.is_dir()
    def component(suffix):
        return source/(suffix+'.json') if replay else source.with_name(source.stem+'-'+suffix+'.json')
    report=read(component('delivery') if replay else source)
    reach=read(component('reach'))
    assert report['scope']==digest and report['inventory']==reach['full']
    for q in (report,reach):assert not q['public'] and not q['accepted']
    full=report['full']
    if source.name=='r1n.json':assert full['bytes']==80122255
    for cat in ('extensions','folders'):
        for k in ('bytes','gzip','best','br','zstd','files'):
            assert full[k]==sum(v[k] for v in report[cat].values())
    for k in ('bytes','gzip','best','files'):
        assert full[k]==sum(v[k] for v in reach['partition'].values())
    assert len(report['negative'])==4 and all(report['negative'].values())
    indexed=report['indexed']
    assert indexed['paths']==full['files']==sum(indexed['methods'].values())
    assert indexed['payload']+indexed['framing']==indexed['bytes']
    assert indexed['payload']==full['unique_best'] and indexed['deficit']==indexed['bytes']-limit
    assert report['solid']['deficit']==report['solid']['bytes']-limit
    assert report['raster_texture']['unique_best']>limit
    assert reach['site_archive']['bytes']==full['unique_gzip']+reach['site_archive']['index']
    assert len(reach['areas'])==5 and len(reach['pilot'])==2
    assert sum(r['leaves'] for r in reach['pilot'].values())==279
    for slug,r in reach['areas'].items():
        assert r['full']['bytes']<active and r['compact']['bytes']<active
        assert r['full_scene_and_1924']['bytes']<=r['full_five_rasters']['bytes']<=r['full']['bytes']
        if slug in reach['pilot']:assert reach['pilot'][slug]['pilot']['bytes']<active
    for name,expected in [('site',full),('pack',reach['all_compact'])]:
        a=reach[name+'_archive']
        assert a['raw']==expected['bytes'] and a['paths']==expected['files'] and a['bodies']==expected['gzip']
        assert a['bytes']==a['deficit']+limit and a['bytes']<=a['bodies']+a['index']
        assert (a['bytes']>limit)==(name=='site')
        if source.name!='r1n.json':
            req=read(component('loopback'))
            assert not req['public'] and not req['accepted']
            assert all(req[name][k]==a[k] for k in ('pin','bodies','raw'))
            assert req[name]['gzip']+req[name]['identity']==a['paths']
        print(source.name,name,a['raw'],a['bodies'],a['bytes'],a['deficit'])


if __name__=='__main__':
    for path in (list(map(Path,sys.argv[1:])) or [HERE/'r1n.json',HERE/'a.json',HERE/'final.json']):
        check(path)
