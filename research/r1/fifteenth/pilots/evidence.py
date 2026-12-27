"""Check signed jobs and counterexamples against private records."""
import json
from hashlib import sha256
from pathlib import Path
import sys

from PIL import Image

cache=Path(sys.argv[1])
here=Path(__file__).resolve().parent
rows={}
for r in json.loads((here/'receipts.json').read_bytes()):
    path=cache/r['key']
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    if 'rows' in r:
        rows[r['key']]=json.loads(path.read_bytes())
        assert len(rows[r['key']])==r['rows']<50
assert Image.open(cache/'eagle.jpg').size==(2020,2768)
assert (cache/'LP0155.pdf').read_bytes().startswith(b'%PDF')
a,=rows['lpc']
b,=rows['status']
assert int(float(a['bbl']))==int(b['bbl'])==3011830026
assert a['lpc_lpnumb']=='LP-00155' and b['bin']=='3029667'
assert b['alt_date_2']=='2004' and '1936' in b['notes']
assert 'glass entrance pavilion' in b['notes']
assert not rows['legacy-yard'] and not rows['now-play']
assert any('201024097' in r['job_description'] and 'FENCE' in r['job_description']
           for r in rows['scope'] if r['job__']=='201024998')
assert any(r['job__']=='201199782' and 'ROOF REPLACEMENT' in r['job_description'] for r in rows['scope'])
assert any(r['job__']=='301053053' and 'ENTRANCE UPGRADE' in r['job_description'] for r in rows['scope'])
assert any(r['job__']=='301065442' and 'SPRINKLER' in r['job_description'] for r in rows['scope'])
selected={r['job__']:r for group in ('legacy-play','legacy-roof','legacy-front')
          for r in rows[group] if r['doc__']=='01' and r['withdrawal_flag']=='0'}
assert '200391147' not in selected
for job in ('201024998','201024097','301053053','301065442','201199782'):
    r=selected[job]
    print(job,r['bin__'],r['fully_permitted'],r.get('signoff_date','unresolved'))
filing,=rows['scope2']
assert 'structural concrete roof slab' in filing['job_description']
modern,=[r for r in rows['now-roof'] if r['job_filing_number']==filing['job_filing_number']=='X00679970-I1']
print(modern['job_filing_number'],modern['bin'],modern['first_permit_date'][:10],modern['signoff_date'][:10])
