"""Offline checks on the daylight study, held observations and pilot filters."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import r1h_light as light

DESIGN=json.loads((light.DESIGN/'design.json').read_bytes())
OBS=json.loads((light.DESIGN/'observations.json').read_bytes())


def test_camera_dates_and_station_scope():
    assert not any(p[k] for p in (DESIGN,OBS) for k in ('public','accepted'))
    spec=DESIGN['areas']
    assert len(spec)==4 and sum(len(v['extra'])+2 for v in spec.values())==12
    assert len(DESIGN['conditions'])==5 and DESIGN['hours']==[9,12,17,22]
    assert set(OBS['station'])==set(DESIGN['dates']).union(*(v['extra'] for v in spec.values()))
    assert OBS['source']==light.NOAA
    assert [OBS['station'][d]['SNWD']['value'] for d in sorted(OBS['station'])]==[None,76,51,0,279,0]
    for key,n in zip(('charlotte_st','eastern_pkwy','union_square','astoria_33_31'),[726,1083,471,428]):
        d=OBS['areas'][key]
        # 220 m geodesic width converted into each scene's projected coordinates.
        assert d['trees']==n and 219.9<d['poses']['plan']['span']<220.1
        assert d['poses']['high']['hfov']==50
        if 'eye' in spec[key]:
            assert d['poses']['eye']['eye'][2]==1.65 and d['poses']['eye']['hfov']==55


def test_ambiguous_unlocated_and_contradicted_trees():
    scene=dict(box=[0,0,10,10],extent=[0,0,10,10],crs=4326)
    survey=[dict(id=str(i),condition='Alive',xy=[i,3],lon=i,lat=3,dbh=7) for i in range(1,8)]
    survey[1]['xy']=survey[2]['xy']
    survey[3]['condition']='Dead'
    survey[4]['dbh']=0
    survey[5]['lat']=15
    assert light.population(scene,survey,{'7'})==([['1',1,3,7]],dict(
        shared=2,not_living=1,missing_diameter=1,edge=1,later=1))


def test_pavilion_ridge_and_reserved_residuals():
    assert OBS['areas']['union_square']['roof_triangles']==56
    shell=light.pavilion({'parts':[[[[-20,-20],[20,-20],[20,20],[-20,20]]]]},[0,0])
    assert len(shell)%3==0 and min(v[2] for v in shell)==5.7
    assert max(v[2] for v in shell)==pytest.approx(10.15)
    assert sum(abs(v[2]-10.15)<1e-8 for v in shell)>=2
    with (light.DESIGN.parent/'atlas/mesh.csv').open() as f:
        rows={r['band']:r for r in csv.DictReader(f) if r['layer']=='4920'}
    missed=rows.pop('unmodeled')
    assert missed['accepted']=='False' and missed['n']=='41' and missed['diff_over_1cm']==''
    assert all(r['accepted']=='False' and int(r['diff_over_1cm'])==0 for r in rows.values())
    assert int(rows['whole']['n'])==567 and int(rows['core']['n'])==468
    assert float(rows['core']['mean_abs'])<.16 and float(rows['edge']['mean_abs'])>1.3


def test_pilot_temporal_holds():
    if not shutil.which('node') or not (ROOT/'viewer/node_modules/typescript').exists():
        pytest.skip('Install the viewer dependencies to exercise pilot handlers')
    log=subprocess.run(['node','scripts/qa_r1h_holds.cjs'],cwd=ROOT,capture_output=True,timeout=90,check=True)
    result=json.loads(log.stdout)
    assert result==json.loads((light.DESIGN/'holds.json').read_bytes())
    assert result['synthetic'] and not result['historicalApproval'] and len(result['cases'])==12


def test_camera_replay_and_unsupported_cases():
    checks=json.loads((light.DESIGN/'checks.json').read_bytes())
    assert checks['accepted'] is checks['public'] is False and checks['payload']==OBS['payload']
    areas=checks['areas']
    assert set(areas)==set(DESIGN['areas'])
    assert sum(v['captures'] for v in areas.values())==618
    assert sum(v['matrix'] for v in areas.values())==420
    assert sum(v['station'] for v in areas.values())==84
    assert areas['union_square']['ray_hits']['context']==40
    assert areas['eastern_pkwy']['ray_hits']['None']==80
    for row in areas.values():
        assert row['max_draws']<250 and row['max_pose_residual']<.001
        assert row['solar_max_error_deg']<.02
        assert set(row['images'])=={'1924','1951','1996','2024'}
        for image in row['images'].values():
            assert image['pass_transfer'] and image['native']>max(.97,image['shifted'])
            assert image['pixels']==900*560
