"""Keep the observed failures, isolation checks and source identities reproducible."""
import csv
import hashlib
import json
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parents[1]
D=BASE/'research/r1/twentyseventh'
sys.path.insert(0,str(BASE/'scripts'))
try:
    from r1u_coverage import build
    from r1y_sources import require
finally:
    sys.path.pop(0)


def rows(name):
    with (D/name).open() as stream:
        return list(csv.DictReader(stream))


def test_scene_inspection_return():
    for stage,count in [('matrix',14),('winter',2),('reserve',1)]:
        data={r['frame']:r for r in rows(stage+'.csv')}
        assert len(data)==3*count
        for name,x in data.items():
            if name.endswith(('-image','-return')):continue
            restored=data[name+'-return']
            assert all(x[k]==restored[k] for k in x if k!='frame')
            assert (x['passed']=='False')==name.startswith('BK2026')
            y=data[name+'-image']
            assert y['year']==x['year'] and y['image']==x['image']
            assert float(y['fixed'])>.94 and y['passed']=='True'
            assert float(y['fixed'])>max(float(y[k]) for k in ('shift','flip','wrong'))
        repeats=json.loads((D/'repeats.json').read_text())[stage]
        assert len(repeats)==count and all(r['maximum']==0 for r in repeats)


def test_mesh_stability_and_source_controls():
    results=json.loads((D/'repeats.json').read_text())
    assert results['delay']['gained']==[results['delay']['held'].removesuffix('.glb')]
    lens=results['lens']
    assert lens['prior']['comparison']['changed']==435
    for mode in ('lens','both'):
        for region in ('primary','comparison'):
            assert lens[mode][region]['n']==lens['prior'][region]['n']
            assert lens[mode][region]['changed']==0
        assert min(lens[mode][k]['changed'] for k in ('enter','leave'))>6000
        data=rows(mode+'.csv')
        assert len(data)==4 and all(r['passed']=='True' for r in data)
    controls=rows('controls.csv')
    assert len(controls)==5 and all(r['passed']=='True' for r in controls)


def test_plate_parent_and_delivery():
    uri=BASE/'viewer/src/scene'
    digest=hashlib.sha256((uri/'MargaretLouisa.webp').read_bytes()).hexdigest()
    plate=json.loads((D.parent/'thirteenth/atlas/plates.json').read_bytes())[0]
    code=(uri/'Frontage.ts').read_text()
    assert digest in code and plate['sha256'] in code
    assert 'exterior plate n10' in code
    assert json.loads((D/'manhattan/plates.json').read_bytes())[0]['sha256']=='478ffa66506b6f341f69255b08a51c8221ebb155f20cf4a83ffbe7cbaefccb6b'
    raw=rows('raw.csv')
    assert len(raw)==496
    for r in raw:require({k:float(r[k]) for k in ('center','shift','kept','wrong')})
    lines=rows('strokes.csv')
    assert len(lines)==320 and all(float(r['p95'])<=3<float(r['p95_east']) for r in lines)


def test_coverage_is_open(tmp_path):
    build(tmp_path,frontage=True)
    matrix=rows(tmp_path/'matrix.csv')
    assert len(matrix)==480 and all(r['status']=='open' for r in matrix)
    assert sum(bool(r['reports']) for r in matrix)==136
    assert len(rows(tmp_path/'observations.csv'))==195
    q=rows('queens/sections.csv')[1]
    assert q['sample']=='test_2017' and q['accepted']=='False'
    assert float(q['two'])<min(float(q[k]) for k in ('fit_one','swapped','old16','current6081'))
