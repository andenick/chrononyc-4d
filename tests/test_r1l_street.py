"""Historical plates, optional geometry and paired street review."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'research/r1/twelfth'


def read(f):
    return json.loads((HERE/(f+'.json')).read_bytes())


@pytest.fixture
def street(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT/'scripts'))
    import r1l_street
    return r1l_street


def test_print_sources(street):
    items=sum(street.library().values(),[])
    assert len({p['sha256'] for p in items})==3
    assert Counter(p['bin'] for p in items)=={'3347227':2,'1078701':1}
    for p in items:
        assert p['url'].startswith('https://archive.org/download/')
        assert 'U.S. public domain' in p['rights'] and p['credit']
        x,y,u,v=p['box']
        assert u>x>=0 and v>y>=0
    assert len(street.BINS)==len(set(street.BINS))==8


def test_filing_receipts(street):
    data=read('street/filings')
    assert set(data['records'])==set(street.BINS)
    assert len({r['sha256'] for r in data['sources']})==6
    for ds,n in zip(street.DATASETS,[4,306,176],strict=True):
        assert sum(r[ds]['rows'] for r in data['records'].values())==n
        for obs in data['records'].values():
            for measure in ['stories','feet']:
                m=obs[ds][measure]
                assert len(m['values'])<=m['positive']<=obs[ds]['rows']
                assert all(v>0 for v in m['values'])
    assert [data['records'][b]['kj4p-ruqc']['stories']['values'] for b in ['4008898','4009053']]==[[3],[2]]


def test_truncation(street,tmp_path):
    for suffix,raw in [('n',b'[{"bin":"4008898","n":"2"}]'),('records',b'[{"bin":"4008898"}]')]:
        file=tmp_path/('kj4p-ruqc'+suffix)
        file.write_bytes(raw)
        file.with_suffix('.receipt').write_text(json.dumps(dict(sha256=street.digest(raw),bytes=len(raw))))
    with pytest.raises(ValueError,match='Truncated'):
        street.counts(tmp_path)
    file.write_bytes(b'[]')
    with pytest.raises(ValueError,match='Changed'):
        street.counts(tmp_path)


def test_arch_trial(monkeypatch,tmp_path,street,capsys):
    monkeypatch.syspath_prepend(str(HERE/'pilots'))
    import variant
    base=tmp_path/'original.glb'
    candidate=tmp_path/'variant.glb'
    variant.arch.build_soldiers_sailors_arch_lod3(base,**variant.SITE)
    capsys.readouterr()
    variant.build(base,candidate)
    assert street.digest(candidate.read_bytes())==street.studies('3347227')['variant']['sha256']
    assert street.digest(base.read_bytes())==read('pilots/variant')['original']
    with pytest.raises(ValueError):
        variant.build(base,candidate)


def test_split(street):
    from shapely.geometry import Polygon
    s=street.studies('1078701')['split']
    assert s['bin']=='1016089' and [p['height'] for p in s['pieces']]==[42.6,60.45]
    a,b=[Polygon(p['parts'][0][0]) for p in s['pieces']]
    assert a.intersection(b).area<1e-9 and a.touches(b)
    trial=read('atlas/score')['observations']['check_returns.json']['1016089']
    assert trial['inset']['study']['n']==943
    assert trial['inset']['study']['mae']<trial['inset']['baseline']['mae']
    assert trial['edge']['study']['mae']>15
    assert all(not street.studies(b) for b in street.BINS if b not in ['1078701','3347227'])


@pytest.mark.parametrize('group',['atlas','independent'])
def test_independent(group):
    subprocess.run([sys.executable,'-B',str(HERE/group/'check.py')],check=True)


def test_all_camera_pairs(street):
    qa=read('street/captures')
    visual=read('street/visual')
    pack=read('street/compact')
    assert not qa['errors'] and not qa['public'] and not qa['accepted']
    assert len(pack['files'])==51 and pack['total_bytes']<45*1024**2
    assert qa['sha256']==read('independent/final')['app']==pack['files']['index.html']['sha256']
    ids=[r['id'] for r in qa['records']]
    assert len(ids)==len(set(ids))==85 and len(qa['files'])==205
    assert sorted(ids)==sorted(sum(visual['sheets'].values(),[]))
    assert len(visual['changed'])==10 and all(i.startswith('3347227-') for i in visual['changed'])
    assert sum(not r['pose']['present'] for r in qa['records'])==12
    assert sum(r['pose']['revised'] for r in qa['records'])==3
    for group in street.DESIGN['targets'].values():
        for b,dates in group.items():
            for d in dates+['2026-12-26']:
                for v in ('eye','study'):
                    assert f'{b}-{d}-{v}' in ids
    for r in qa['records']:
        for name in [r['ref'],r['id']+'.png',r['id']+'.jpg']:
            assert len(qa['files'][r['area']+'/'+name])==64
