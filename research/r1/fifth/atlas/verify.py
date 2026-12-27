"""Check the inventory, including excluded layers, without the private review cache."""
import csv
import json
import hashlib
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
with (root/'inventory.csv').open() as stream:
    inventory = list(csv.DictReader(stream))
with (root/'duplicates.csv').open() as stream:
    groups = list(csv.DictReader(stream))
report = json.loads((root/'summary.json').read_text())
for area, total, served in [('union_square',467,313),('astoria_33_31',840,799)]:
    original = json.loads((root.parents[2]/'expansion'/f'{area}.json').read_text())
    rows = [r for r in inventory if r['area']==area]
    assert len(rows)==len({r['id'] for r in rows})==total
    assert sum(r['served']=='yes' for r in rows)==served
    assert sum(report[area]['sources'][k]['features'] for k in original['snapshots'])==total
    source = {f['id']:f for f in original['features']}
    for r in rows:
        f=source[r['id']]
        assert r['geometry_sha256']==hashlib.sha256(json.dumps(f['geom'],separators=(',',':')).encode()).hexdigest()
        assert r['reason'] and r['source']==f['source']
        assert (r['served']=='yes') == (f['kind'] in ('building','historic','monument'))
        if r['served']=='yes':
            assert r['current']=='inside'
        for axis,low,high in [('x_m','west_m','east_m'),('y_m','south_m','north_m')]:
            assert float(r[low])<=float(r[axis])<=float(r[high])
    for group in groups:
        if group['area']!=area:
            continue
        assert group['id_a'] in source and group['id_b'] in source
        assert group['id_a'] < group['id_b']
    print(f'{area}: {total} observations, {served} served, {total-served} context exclusions')
assert len(inventory)==1307
with (root/'sources.csv').open() as stream:
    sources = list(csv.DictReader(stream))
with (root/'overlap.csv').open() as stream:
    overlaps = list(csv.DictReader(stream))
assert len(sources)==len({(r['area'],r['source'],r['row']) for r in sources})==2305
assert sum(len(v["sources"]) for v in report.values())==22
assert Counter((r["area"],r["source"]) for r in sources)==Counter({
    (area,k):s["source_rows"] for area,v in report.items() for k,s in v["sources"].items() if s["source_rows"]})
parts = [(r['area'],r['source'],part) for r in sources if r['role']=='feature_parts'
         for part in r['targets'].split('|')]
assert Counter(parts)==Counter((r['area'],r['source'],r['id']) for r in inventory)
assert len(groups)==len({(r['area'],r['id_a'],r['id_b']) for r in groups})==248
assert len(overlaps)==87
assert {(r['area'],r['current'],r['former']) for r in overlaps}=={
    (r['area'],r['id_a'],r['id_b']) for r in groups if 'cross_epoch_overlap' in r['relations']}
coeligible = [r for r in overlaps if r['disposition']=='coeligible']
assert len(coeligible)==13
assert sum(float(r['iou'])>=.5 for r in coeligible)==4
receipts = {r['id']:r for r in json.loads((root/'receipts.json').read_text())}
assert len(receipts)==14
with (root/'actions.csv').open() as stream:
    actions = list(csv.DictReader(stream))
assert len(actions)==89 and len({r['identifier'] for r in actions})==18
for r in actions:
    assert 1<=int(r['row'])<=receipts[r['receipt']]['returned']
with (root/'frames.csv').open() as stream:
    frames = list(csv.DictReader(stream))
assert len({r['frame'] for r in frames})==len(frames)==28
assert sum(bool(r['stroke_3px']) for r in frames)==12
for r in frames:
    assert float(r['expected_r'])>.9 and float(r['mirrored_r'])<.4
    if r['stroke_3px']:
        assert float(r['stroke_3px'])==1
