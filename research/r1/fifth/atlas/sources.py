"""Trace all original municipal snapshot rows. Assess temporal collisions before R1E."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

from reconcile import AREAS, REPO, ROOT, EXPANSION

sys.path.insert(0, str(REPO/'scripts'))
from assemble_expansion import LAYERS, attributes, key

cache = Path(sys.argv[1])
rows = []
overlaps = []
with (ROOT/'duplicates.csv').open() as handle:
    pairs = list(csv.DictReader(handle))


def interval(r):
    if not r.get('built'):
        return None
    if r['kind']=='historic' and not r.get('end'):
        return None
    start = r['built']+1
    if r.get('bin')=='1017788' and r['kind']=='building':
        start = max(start,1956)
    return start,min(2025,r.get('end',2026)-1)


for area in AREAS:
    slug = area['slug']
    src = json.loads((EXPANSION/f'{slug}.json').read_text())
    features = {r['id']:r for r in src['features']}
    ids = defaultdict(list)
    for r in features.values():
        ids[r['id'].rsplit('-',1)[0]].append(r['id'])
    linked = []
    for code,receipt in src['snapshots'].items():
        packet = json.loads((cache/f'{slug}-{code}.json').read_text())
        assert hashlib.sha256(packet['payload'].encode()).hexdigest()==receipt['sha256']
        payload = json.loads(packet['payload'])
        for n,row in enumerate(payload,1):
            targets = []
            if code in LAYERS:
                suffix,_ = attributes(row,LAYERS[code],area,{}, {})
                identifier = f'{code}-{suffix}'
                targets = ids[identifier]
                assert targets
                linked.extend(targets)
                reason = 'feature_parts'
            elif code in ['64uk-42ks','gpmc-yuvp']:
                field,size = ('bbl',10) if code=='64uk-42ks' else ('bin',7)
                identifier = key(row.get(field),area['prefix'],size)
                matches = [r for r in payload if identifier and key(r.get(field),area['prefix'],size)==identifier]
                if not identifier:
                    reason='invalid_key'
                elif len(matches)>1:
                    reason='nonunique_key'
                else:
                    targets = [r['id'] for r in features.values() if r['kind']=='building' and r.get(field)==identifier]
                    reason = 'attribute_match' if targets else 'no_current_footprint_key'
            else:
                assert code=='buis-pvji'
                identifier = row.get('lpc_lpnumb','')
                reason = 'designation_metadata_only'
            rows.append(dict(area=slug,source=code,row=n,identifier=identifier or '',
                role=reason,targets='|'.join(sorted(targets)),
                row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()))
    assert sorted(linked)==sorted(features)
    for pair in pairs:
        if pair['area']!=slug or 'cross_epoch_overlap' not in pair['relations']:
            continue
        a,b = [features[pair[k]] for k in ('id_a','id_b')]
        x,y = interval(a),interval(b)
        start,end = (max(x[0],y[0]),min(x[1],y[1])) if x and y else (1,0)
        overlaps.append(dict(area=slug,current=a['id'],former=b['id'],
            current_bin=a.get('bin',''),former_bin=b.get('bin',''),iou=pair['iou'],m2=pair['overlap_m2'],
            disposition=('unresolved_dates' if not x or not y else ('disjoint_years' if end<start else 'coeligible')),
            first=start if start<=end else '',last=end if start<=end else ''))
for file,data in [('sources',rows),('overlap',overlaps)]:
    with (ROOT/f'{file}.csv').open('w') as handle:
        table = csv.DictWriter(handle,fieldnames=data[0],lineterminator='\n')
        table.writeheader()
        table.writerows(data)
