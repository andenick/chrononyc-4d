"""Offline audit. Pass the parent directory containing the private receipt caches."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
cache = root / 'r1p-pilots'
survey = root / 'r1h-pilots/A2'
receipts = json.loads((here / 'receipts.json').read_text())
cases = json.loads((here / 'expect.json').read_text())
assert [x['id'] for x in cases] == ['V-BX-07', 'V-BK-06']
assert len(receipts) == len({x['id'] for x in receipts})
for r in receipts:
    key = r['id']
    path = survey if key == 'A2' else cache / key
    if r['status'] != 200:
        assert key in ('i7', 'i8') and r['sha256'] is None
        continue
    assert path.stat().st_size == r['size']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256'], key
    if key.startswith('jm'):
        assert '/metadata/' in r['url']
        assert json.loads(path.read_text())['metadata']['access-restricted-item'] == 'true'
        assert not any('/download/' + r['url'].split('/')[-1] + '/' in x['url'] for x in receipts)

pages = subprocess.check_output(['pdftotext','-layout',str(survey),'-']).decode().split('\f')
assert all(w in pages[12] for w in ('10,000','2003','Documented','All Façades','Double Hung'))
jobs = json.loads((cache / 'wall').read_text())
rows = {(j['job__'], j['doc__']):j for j in jobs}
assert len(jobs) == 11 and len(rows) == 7
for job, flag, permit, signed in [('200542109','1','10/18/2002','04/06/2011'),
                                  ('200830495','0','08/23/2005','09/07/2006'),
                                  ('301904580','0','11/03/2006','05/22/2023')]:
    j = rows[job,'01']
    assert (j['withdrawal_flag'],j['fully_permitted'],j['signoff_date']) == (flag,permit,signed)
scan = ET.parse(cache / 'ar-scan')
for n,p in [(19,98),(25,104),(27,106)]:
    assert int(scan.find(f'.//page[@leafNum="{n}"]/pageNumber').text) == p
for name,n,start,needle in [('xml7',2,61,'dedicated, 360, edit., 346; opens central bldg., 210'),
                             ('xml8',7,7,'Ingersoll Memorial, 333')]:
    lines = ET.parse(cache / name).findall('.//OBJECT')[n].findall('.//LINE')
    assert needle in ' '.join(w.text or '' for l in lines[start:start+2] for w in l.findall('WORD'))
note = (cache / 'a5').read_text().split('Workmen Invited')[-1][:350]
assert all(s in note for s in ['Ingersoll Memorial','Brooklyn Public Library','March 29'])
print(len(receipts),'receipts including two failures. School, job dates, leaf numbers and event locators checked.')

# Relative projected widths. The school survey graphic is diagrammatic.
from math import dist
scene_file = root/'r1o/b/pack/review/charlotte_st/scene.json'
scene = json.loads(scene_file.read_text())
school, = (r for r in scene['records'] if r.get('bin') == '2009865')
ring = school['parts'][0][0]
wide = dist(ring[2],ring[19])
center = dist(ring[9],ring[10])
print('R1O scene',hashlib.sha256(scene_file.read_bytes()).hexdigest())
print('widths m',wide,center,'projection/width',center/wide,'A2 diagram',(504-332)/(650-187))
assert round(center/wide,4) == .3613 and school['height'] == 26.31
