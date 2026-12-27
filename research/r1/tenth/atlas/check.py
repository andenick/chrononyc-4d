"""Offline consistency gate for surveyed location and corner identity candidates."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
anchors=json.loads((HERE/'anchors.json').read_text())
assert not anchors['approved']
assert {row['bin'] for row in anchors['corners']}=={'4008898','4009053','4008438','4430932','4430931'}
assert not any(row.get('entrance') for row in anchors['corners'])
assert anchors['washington']['parks_id']==1676
assert anchors['washington']['historic_xy'] is None
assert {row['layer'] for row in anchors['surveys']}=={'9306','4920'}
assert all(row['n']>0 for row in anchors['surveys'])
print('Checked identity controls, unresolved placements and both surveys.')
receipts=json.loads((HERE/'receipts.json').read_text())
sources={r['id']:r for r in receipts}
assert len(sources)==len(receipts)==90
for record in receipts:
    assert record['public_export'] is False
    if record['http'] in (200,206):
        assert len(record['sha256'])==64 and record['bytes']>0
for key in ('CMA1.jpg','CMA2.jpg'):
    assert 'CC0' in sources[key]['access']
assert anchors['washington']['xy']==json.loads((HERE/'freeze.json').read_text())['xy']
for rec,expected in zip(anchors['surveys'],[(58,49,82),(6,6,4)],strict=True):
    pedestal=rec['bands']['pedestal_band_m']
    high=rec['bands']['upper_band_m']
    assert (pedestal['n'],pedestal['upper_box_hits'],high['n'])==expected
    assert pedestal['median_abs_top_delta']<.5 and pedestal['median_max_overrun'][0]<.5
    assert sum(r['count'] for k,r in sources.items() if k.startswith('L'+rec['layer']+'_'))>0
for d in anchors['directories']:
    assert d['address_only'] and '/page/n'+str(d['page'])+'/' in sources[d['key']+'scan']['url']
main=next(row for row in anchors['corners'] if row['bin']=='4008898')
assert main['lot_year']==1924 and main['bbl']=='4006230038'
assert main['dcwp']['3302 31ST AVE']['first']=='1999-04-27'
assert main['dcwp']['3105 33RD ST']['n']==3
assert len({row['bbl'] for row in anchors['corners']})==4
print('Receipts, layer counts and dated address controls verified.')
before,after=[json.loads((HERE/(name+'.json')).read_text()) for name in ('first','final')]
assert before['app']!=after['app'] and not after['approved']
for slug,row in after['sites'].items():
    assert row['result']!=before['sites'][slug]['result']
    assert row['center_delta_m']<.05
    assert all(row[k]==before['sites'][slug][k] for k in row if k!='result')
print('Same two transfer sheets and selection measurements in revised build.')
