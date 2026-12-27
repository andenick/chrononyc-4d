"""Read-only, offline. Optionally pass the approved JPEG directory, then recovered QA."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
from collections import Counter

D = Path(__file__).resolve().parent
receipts = json.loads((D / 'receipts.json').read_bytes())


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def verify(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, path
    return data


verify(D / 'design.json', receipts['design'])
review, trace, scope = [rows(D / (k + '.csv')) for k in ('review', 'trace', 'scope')]
key = lambda r: (r['id'], r['observation'])
assert list(map(key, review)) == list(map(key, scope)) == list(map(key, trace))
assert len(set(map(key, review))) == len(review) == 9
assert all(r['status'] == 'open' and r['report'] == 'R1AO_QUEENS.md' for r in review)
assert Counter(r['scope'] for r in scope) == dict(district=5, proposal=1, rejected=3)
triage = {r['id'] for r in rows(D.parents[1] / 'fortieth/queens/triage.csv')}
ids = {r['id'] for r in review}
assert ids & triage == {'QN/E03/T' + k for k in ['05','06','08','09']}
sources = receipts['sources']
pages = ['c04p37','c04p100','c05p381','c05p381','c05p381','c05p655','c05p796','mu298','mu298']
assert set(receipts['retained']) == set(pages)
for row, name in zip(trace, pages):
    item = sources[name]
    assert row['url'] == item['url'] and row['sha256'] == item['sha256']
    assert re.fullmatch(r'https://archive.org/download/[\w.-]+/page/[\w.-]+\.jpg', row['url'])
    assert row['locator'] and item['status'] == 200
size = sum(sources[k]['size'] for k in set(pages))
assert size == 2061414 and size <= 2500000
if len(sys.argv) > 1:
    for k in set(pages):
        rec = sources[k]
        path = Path(sys.argv[1]) / (rec['sha256'] + '.jpg')
        data = verify(path, rec['sha256'])
        assert data.startswith(b'\xff\xd8') and len(data) == rec['size']
    print(len(set(pages)), 'JPEGs verified, bytes', size)
if len(sys.argv) > 2:
    for folder, group in receipts['prior'].items():
        base = Path(sys.argv[2]) / folder
        report = json.loads((base / 'report.json').read_bytes())
        assert report['index'] == group['index']
        for name, digest in group['captures'].items():
            verify(base / name, digest)
            if folder == 'read':
                assert report['frames'][Path(name).stem]['sha256'] == digest
        print(folder, len(group['captures']), 'captures verified')
# Arithmetic controls on manual transcriptions. No inference about collection or execution.
assert 2960 + 1040 == 4000
assert 2 + 2 == 4
print(len(review), 'open readings in', len(ids), 'questions,', len(ids & triage), 'prior blanks')
