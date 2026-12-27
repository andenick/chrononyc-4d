"""Offline register, JPEG and R1AO capture checks. Run with no arguments for register only."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys

D = Path(__file__).resolve().parent
r = json.loads((D / 'receipts.json').read_bytes())


def checked(p, digest):
    data = p.read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, p
    return data


def table(name):
    with (D / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


checked(D / 'design.json', r['design'])
review, trace, scope = map(table, ['review', 'trace', 'scope'])
assert len(review) == len(scope) == 8 and len(trace) == 11
key = lambda row: (row['id'], row['observation'])
assert set(map(key, review)) == set(map(key, trace)) == set(map(key, scope))
assert all(x['status'] == 'open' and x['report'] == 'R1AP_QUEENS.md' for x in review)
assert all(x['scope'] in {'rejected', 'district'} for x in scope)
sources = r['sources']
assert {x['sha256'] for x in trace} == {sources[k]['sha256'] for k in r['retained']}
assert set(r['warnings']) == {sources['onn93']['sha256']}
leaves = 'mun297 a99 a100 mun308 mun308 k67 onn93 onn93 onn93 b24 b25'.split()
for name, row in zip(leaves, trace):
    page = sources[name]
    assert page['sha256'] == row['sha256'] and row['url'] == page['url']
    assert re.fullmatch(r'https://archive.org/download/[a-zA-Z0-9_.-]+/page/[a-zA-Z0-9_.-]+\.jpg', page['url'])
    assert row['locator'] and page['status'] == 200
# Individual amounts in cents, 1916 pp24 and 25. Stop before repaving.
cents = [127845,41460,2974317,1787330,693439,14911,31347,209532,162518,133878,111596,197921,59953,2112734,2166781,753386,2355441,488945,513364,33006,219257,3615026,783203,1815203,500399,211446,960306,200602,140733,184031,1147177,820971,319185,297401,689904,913538,241472]
assert len(cents) == 37 and sum(cents) == 28029558
assert cents[29 + 1] == 1147177 and cents[29 + 5] == 689904
assert sum(cents) - cents[30] + cents[34] != 28029558
print('1916 completed contracts', len(cents), sum(cents), 'cents')
with (D.parents[1] / 'fortyfirst/priorities.csv').open() as f:
    first = {row[0] for row in csv.reader(f) if row[0].startswith('QN/E0') and row[1]=='evidence' and not row[-2]}
assert {x['id'] for x in review} & first == {'QN/E02/T05','QN/E02/T09','QN/E03/T12'}
print('8 open readings, 11 citations, 3 previously blank questions')
if len(sys.argv) > 1:
    total = 0
    for k in r['retained']:
        p = sources[k]
        data = checked(Path(sys.argv[1]) / (p['sha256']+'.jpg'), p['sha256'])
        assert data.startswith(b'\xff\xd8') and len(data) == p['size']
        total += len(data)
    assert total == 3212779
    print('8 verified JPEGs, bytes', total)
if len(sys.argv) > 2:
    folder = Path(sys.argv[2]) / 'areas'
    report = json.loads((folder / 'report.json').read_bytes())
    assert report['index'] == r['index'] and len(r['frames']) == 5
    for file, sha in r['frames'].items():
        checked(folder / file, sha)
        item = report['items'][file]
        assert item['sha256'] == sha
        assert item['state']['selection'] == ('withheld' if file.endswith('-1924.jpg') else 'visible')
    print('5 verified R1AO captures')
