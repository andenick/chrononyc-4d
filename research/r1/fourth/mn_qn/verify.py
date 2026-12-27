"""Test the compositional geographic diagnostic without accessing source rasters."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent
with (root / 'residuals.csv').open() as handle:
    points = list(csv.DictReader(handle))
summary = json.loads((root / 'results.json').read_text())
for area in ['MN','QN']:
    pts = [row for row in points if row['area'] == area]
    assert len(pts) >= 12 and len({i['id'] for i in pts}) == len(pts)
    assert all(i['role'] == 'check_only' for i in pts)
    for mode in ['app','ny','bad']:
        dist = sorted(math.hypot(*(float(i[mode+'_'+d])-float(i['axis_'+d]) for d in 'en')) for i in pts)
        assert abs(dist[math.ceil(len(dist)*.95)-1]-summary[area][mode]['p95_m']) < .003
        assert abs(math.sqrt(sum(v*v for v in dist)/len(dist))-summary[area][mode]['rmse_m']) < .003
    assert summary[area]['status'] == 'HOLD'
    assert summary[area]['bad']['rmse_m'] > summary[area]['app']['rmse_m']
print('PASS: 2 geographic diagnostics, no fit or approval')
intervals = json.loads((root/'intervals.json').read_text())
replay = json.loads((root/'replay.json').read_text())
assert len(intervals) == 4
with (root/'groups.csv').open() as handle:
    groups = list(csv.DictReader(handle))
for area in ('MN', 'QN'):
    assert replay[area]['checks'] == summary[area]['checks'] == {'MN':16, 'QN':22}[area]
    assert replay[area]['max_delta_m'] < .001
    assert summary[area]['fit'] == 0
    for name in ('app','ny'):
        assert summary[area][name]['p95_m'] - 9 > 7
        table = {row['group']: row for row in groups if row['area']==area and row['mode']==name}
        for labels in [('in','collar'),('NW','NE','SW','SE')]:
            assert sum(int(table[k]['n']) for k in labels) == summary[area]['checks']
        assert float(table['in']['rmse']) > 4 and float(table['in']['p95']) > 7
print('PASS: 4 spacing probes, 38 replayed checks, 4 in-window holds')

with (root/'frames.csv').open() as handle:
    screens = list(csv.DictReader(handle))
assert len(screens)==48 and len({(i['pass'],i['frame']) for i in screens})==48
for shot in screens:
    assert float(shot['source_corr']) > float(shot['inverted_corr'])
    assert (int(shot['orange_pixels'])==0) == (shot['selection']=='withheld')
    expected = 0 if shot['selection']=='withheld' else int(shot['predicted_stroke_px'])
    assert int(shot['within_3px']) == expected
by_run = {k: {s['frame']: s for s in screens if s['pass']==k}
          for k in ['second-views','studies','focus','verified-studies']}
assert all(len(rows)==12 for rows in by_run.values())
for name,shot in by_run['focus'].items():
    for key in ['frame_sha256','source_sha256','model_date','selection']:
        assert by_run['verified-studies'][name][key] == shot[key]
print('PASS: 48 frame observations, 12 packaged digests and vertical-inversion controls')
