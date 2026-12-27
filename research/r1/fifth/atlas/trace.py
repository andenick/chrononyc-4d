"""Private packet audit. Preserve only row locators and digests for cited actions."""
from pathlib import Path
import csv
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
cache = Path(sys.argv[1])
jobs = set('''421302156 420963577 104582033 PMW-08-1780 102240219 LPC-25-02548
M01100366-S2 401520902 401596144 420164119 420164128 420092278 101880243 400612690
421018035 401469709 401481883 421242989'''.split())
columns = ('job__','job_number','job_filing_number','regulation_number','docket')
out = []
for receipt in json.loads((root/'receipts.json').read_text()):
    payload = (cache/receipt['id']).read_bytes()
    assert hashlib.sha256(payload).hexdigest()==receipt['sha256']
    if 'returned' not in receipt:
        continue
    rows = json.loads(payload)
    assert len(rows)==receipt['returned']
    for pos,row in enumerate(rows,1):
        for key in columns:
            if row.get(key) in jobs:
                out.append(dict(receipt=receipt['id'],row=pos,column=key,identifier=row[key],
                      row_sha256=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()))
assert {r['identifier'] for r in out}==jobs
with (root/'actions.csv').open('w') as handle:
    writer=csv.DictWriter(handle,fieldnames=list(out[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
print(len(out),'row references across',len(jobs),'cited actions')
