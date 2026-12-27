"""The compact study package must fail closed on altered or unrelated content."""
from hashlib import sha256
import importlib
import json
from pathlib import Path

import pytest

from chrononyc.hero_landmarks_lod3 import build_soldiers_sailors_arch_lod3


@pytest.fixture
def delivery(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'scripts'))
    return importlib.import_module('r1d_delivery')


@pytest.mark.parametrize('year,extent',[(1892,23.6),(1898,29.6),(1900,29.6),(1901,29.6)])
def test_study_extrema_and_lock(delivery,tmp_path,year,extent):
    file=build_soldiers_sailors_arch_lod3(tmp_path/'study.glb',study_year=year)
    assert delivery.check_phase(file,'3347227',year)==extent
    with pytest.raises(ValueError,match='Study height'):
        delivery.check_phase(file,'3347227',1898 if year==1892 else 1892)


def test_package_links_and_limits(delivery,tmp_path):
    (tmp_path/'record').write_bytes(b'approved')
    (tmp_path/'link').symlink_to('record')
    with pytest.raises(ValueError,match='Link'):
        delivery.inventory(tmp_path)
    (tmp_path/'link').unlink()
    with (tmp_path/'record').open('wb') as f:
        f.truncate(10_000_001)
    with pytest.raises(ValueError,match='size'):
        delivery.inventory(tmp_path)


@pytest.mark.parametrize('fault', ['scene','bytes','extra','order','public'])
def test_closed_package(delivery,tmp_path,monkeypatch,fault):
    # Fixture covers the graph and pin checks independently from geometry.
    root=tmp_path/'pack'
    full=tmp_path/'full'
    def put(path,body):
        (root/path).parent.mkdir(parents=True,exist_ok=True)
        (root/path).write_bytes(body)
        return sha256(body).hexdigest()
    def source(path):
        return {'path':path,'sha256':put(path,path.encode())}
    pins={}
    for i in range(5):
        slug='area'+str(i)
        scene=dict(public=False,images={str(y):source(f'{i}-{y}') for y in [1924,1947,1951,1996,2024]},records=[])
        if i==0:
            for j in range(9):
                path=f'{j}.glb'
                row=dict(mesh=path,mesh_sha256=put(path,b'asset'))
                if j<2:
                    uid=list(delivery.PHASES)[j]
                    row.update(bin=uid,studies=[dict(year=y,**source(str(y))) for y in delivery.PHASES[uid]])
                scene['records'].append(row)
            if fault=='order':
                scene['records'][0]['studies'].reverse()
            if fault=='public':
                scene['public']=True
        path=Path('review')/slug/'scene.json'
        body=json.dumps(scene).encode()
        pins[slug]=put(path,body)
        (full/path).parent.mkdir(parents=True)
        (full/path).write_bytes(body)
    put('index.html',('const revisions='+json.dumps(pins)+';').encode())
    base={'layers':pins,'files':{k:v['sha256'] for k,v in delivery.inventory(root).items()},'sha256':'fixture'}
    monkeypatch.setattr(delivery,'check_phase',lambda p,b,y:delivery.PHASES[b][y])
    if fault=='scene':
        put('review/area0/scene.json',b'{}')
    if fault=='bytes':
        put('0-1924',b'0-2024')
    if fault=='extra':
        assert delivery.reconcile(full,root,base)['historical_approval'] is False
        put('unrelated',b'no')
    with pytest.raises(ValueError,match={'scene':'Scene pin','bytes':'Payload mismatch','extra':'Unreferenced',
                                         'order':'Milestone order','public':'Different data'}[fault]):
        delivery.reconcile(full,root,base)


def test_pilot_worker_required(delivery,tmp_path):
    from r1_candidate_audit import check_minimap_worker
    rel=Path('assets/maplibre-gl-worker.mjs')
    ref=Path(__file__).resolve().parents[1]/'viewer/public'/rel
    with pytest.raises(ValueError, match='minimap worker'):
        check_minimap_worker(tmp_path)
    (tmp_path/rel).parent.mkdir()
    (tmp_path/rel).write_bytes(b'incomplete')
    with pytest.raises(ValueError, match='minimap worker'):
        check_minimap_worker(tmp_path)
    (tmp_path/rel).write_bytes(ref.read_bytes())
    check_minimap_worker(tmp_path)
