"""Regression tests for the privately sampled camera targets."""
import csv
from pathlib import Path

D = Path(__file__).resolve().parent
with (D / 'roofs.csv').open() as stream:
    rows = list(csv.DictReader(stream))
assert len(rows)==6
for layer in ('4920','9306'):
    lookup = {r['bin']:r for r in rows if r['layer']==layer}
    assert set(lookup)=={'1016108','4008898','4009053'}
    assert float(lookup['4009053']['local_n']) > 0 > float(lookup['4008898']['local_n'])
    for r in lookup.values():
        assert int(r['ground_n']) > 0 and int(r['roof_n']) > 0
        assert float(r['z90'])>=float(r['z50'])>=float(r['z10'])>float(r['ground_z'])
        assert r['accepted']=='False'
print('Six candidate roof comparisons checked. Registration remains open.')
def data(k):
    with (D/(k+'.csv')).open() as stream:
        return list(csv.DictReader(stream))

errors = {(r['band'],r['model']):r for r in data('holdout')}
assert errors['all','hip']['n']=='468'
for band in ['north_end','south_end','central','all']:
    assert float(errors[band,'hip']['mean_abs']) < float(errors[band,'same_extent_gable']['mean_abs'])
assert all(float(r['outside_m'])>8 for r in data('dining'))
assert len(data('tree_checks'))==76
print('Reserved strip, dining geocodes and tree sample checks passed.')
mesh = {(r['layer'],r['band']):r for r in data('mesh')}
for layer in ['4920','9306']:
    assert mesh[layer,'whole']['diff_over_1cm']=='0'
    assert int(mesh[layer,'core']['n'])+int(mesh[layer,'edge']['n'])==int(mesh[layer,'whole']['n'])
    assert float(mesh[layer,'edge']['mean_abs']) > float(mesh[layer,'core']['mean_abs'])
assert mesh['4920','core']['mean_abs']==errors['all','hip']['mean_abs']
print('Exported geometry and edge checks passed.')
