"""Regression controls for the R1Z disagreement packet and visible ground tests."""
import csv
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
D=HERE/'research/r1/twentysixth'
sys.path.insert(0,str(HERE/'scripts'))
try:
    from r1u_coverage import build
    from r1y_cases import read,TARGET
    from r1y_sources import require
finally:
    sys.path.pop(0)


def rows(path):
    with (D/path).open() as f:return list(csv.DictReader(f))


def test_secondary_geometry():
    book=read(D.parent/'twentyfifth/intersections.json')
    count=0
    for group in read(TARGET).values():
        for item in group:
            alt=item['alternate']
            m=book[item['id']]['overlaps']
            assert bool(alt)==(len(m)>=2 and m[1]['share']>=.1)
            if alt:
                count+=1
                assert alt['id']==m[1]['id']!=m[0]['id']
                assert alt['union']==round(m[1]['iou']*100,1)
                assert alt['percent']==round(m[1]['share']*100,1)
    assert count==3
    shifts={r['shift']:float(r['lead_m2']) for r in rows('queens/shift.csv')}
    assert shifts['0']>0>shifts['0.5']


def test_496_displayed_source_rows():
    raw=rows('raw.csv')
    assert len({(r['uid'],r['year'],r['layer']) for r in raw})==496
    assert sum(r['layer']=='alternate' for r in raw)==12
    for r in raw:require({k:float(r[k]) for k in ['center','shift','kept','wrong']})
    checks=rows('strokes.csv')
    assert len(checks)==320 and all(float(r['p95'])<=3<float(r['p95_east']) for r in checks)


def test_controls_detect_upside_down_source_and_both_lens_regions():
    def metric(name):
        return {r['frame']:r for r in rows(name+'.csv')}
    baseline=metric('prior')['fallback']
    assert float(baseline['flip'])>float(baseline['fixed'])
    revised=metric('b')
    assert float(revised['fallback']['fixed'])>float(revised['fallback']['flip'])
    assert {k for k,v in revised.items() if v['passed']=='False'}=={'BK1996','BK2026'}
    assert revised['late']['image']==revised['retry']['image']=='1996'
    regional=metric('lens')
    assert set(regional)=={mode+'-'+side for mode in ('split','loupe') for side in ('primary','comparison')}
    for key,row in regional.items():
        assert int(row['n'])>100
        assert row['image']==('2024' if key.endswith('-comparison') else '1951')
        assert float(row['fixed'])>max(float(row[k]) for k in ['flip','shift','wrong'])


def test_no_advancement(tmp_path):
    build(tmp_path,transitions=True)
    data=rows(tmp_path/'matrix.csv')
    assert len(data)==480 and all(item['status']=='open' for item in data)
    assert sum(bool(item['reports']) for item in data)==106
    assert sum(int(item['R1T_through_R1Z_observations']) for item in data)==156


def test_winter_diagnostic_does_not_clear_1996():
    paired={r['frame']:r for r in rows('paired.csv')}
    snow={r['frame']:r for r in rows('snow.csv')}
    assert len(paired)==7 and len(snow)==6
    for year in ('2024','1996'):
        prefix='BK2026-'+year
        for suffix in ('','-summer'):
            r=paired[prefix+suffix]
            assert float(r['kept'])>=.25
            assert r['passed']==('True' if suffix else 'False')
        for variant in ('original','diagnostic','restore'):
            r=snow[prefix+'-'+variant]
            assert r['image']==year and r['year']=='2026'
            assert int(r['n'])==62666
            win=float(r['fixed'])>max(float(r[k]) for k in ('shift','flip','wrong'))
            assert win==(variant=='diagnostic' and year=='2024')
            assert r['passed']==str(win)
        assert snow[prefix+'-original']['fixed']==snow[prefix+'-restore']['fixed']
        assert float(snow[prefix+'-diagnostic']['fixed'])>float(snow[prefix+'-original']['fixed'])
