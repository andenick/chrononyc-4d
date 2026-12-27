"""Frozen R1O controls. These verify receipts only, never historical acceptance."""
import json
from pathlib import Path
import pytest

BASE=Path(__file__).resolve().parents[1]/'research/r1/fifteenth'


def read(name):
    return json.loads((BASE/(name+'.json')).read_bytes())


def test_private_raster_repeatability():
    a=read('reader/first')
    b=read('reader/captures')
    assert a['pin']!=b['pin']==read('storage/final-loopback')['pack']['pin']
    assert not a['errors'] and not b['errors'] and b['webgl'] is False
    assert b['captures'].keys()==a['captures'].keys()
    assert len(b['captures'])==100
    for key,record in b['captures'].items():
        before=a['captures'][key]
        assert record['source']==before['source']
        frames=record['rgba_3_frames']
        assert len(frames)==3 and len(set(frames))==1
        assert (record['sha256']!=before['sha256'])==(key.startswith('charlotte_st-') and '-detail-' in key)
        if key.endswith('-raster'):
            assert record['samples']>100000
            assert 0<=record['mae']<2


@pytest.mark.parametrize('area',list(read('reader/design')['controls'])+['separate_3029669'])
def test_date_and_shape(area):
    rows=read('reader/captures')['captures']
    for year in (1924,1947,1951,1996,2024):
        row=rows[f'{area}-{year}-detail-lines']['view']
        assert row['year']==year
        expected=year
        if year==1947:
            expected=1941 if area in ('charlotte_st','astoria_33_31') else 1940
        assert row['date']==f'{expected}-07-01'
        assert row['selected']
        assert row['visible']==(year>dict(union_square=1955,astoria_33_31=1924,separate_3029669=2026).get(area,0))
        assert row['count']==rows[f'{area}-{year}-fit-lines']['view']['count']


def test_photograph_integrity(monkeypatch):
    monkeypatch.syspath_prepend(str(BASE.parents[2]/'scripts'))
    from r1o_stage import PLATE
    check=read('atlas/plate-b')
    assert check['app']==read('atlas/review-b')['app']==read('pilots/browser-b')['app']
    assert check['retried']==PLATE['sha256']!=check['rejected']
    assert not check['errors'] and not check['view']['visible']
    assert check['view']['selected']=='5zhs-2jue-170387-0'
