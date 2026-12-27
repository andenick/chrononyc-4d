"""Bind private reference images and matched camera captures into a local, script-only field review."""
import base64
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'research/r1/thirtyfirst'
SITES=['eastern_pkwy','charlotte_st','union_square','astoria_33_31']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def reference_assets(previous,qa):
    images={}
    def add(name,p,pin):
        if sha(p)!=pin or name in images:
            raise ValueError('Unrecognized input '+name)
        mime='png' if p.suffix=='.png' else 'jpeg'
        images[name]='data:image/'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
    prior=json.loads((HERE.parent/'thirtieth/verification.json').read_bytes())
    sheet=previous/'areas-c/report.json'
    if sha(sheet)!=prior['captures']['areas-c']['report']:
        raise ValueError('Changed map controls')
    frames=json.loads(sheet.read_bytes())['items']
    for area in SITES:
        camera=None
        for pair in ['1924-1924','1924-2026','1951-2026','1996-2026','2024-2026']:
            key=area+'-'+pair
            file=key+'.jpg'
            frame=frames[file]
            if camera is not None and frame['state']['camera']!=camera:
                raise ValueError('Camera changed')
            camera=frame['state']['camera']
            add(key,previous/'areas-c'/file,frame['sha256'])
    add('union_square',previous/'comparison.jpg','a827c8f6e0d7ccaf61dd33fe73e0911c6f66abe93c98bbb249c5fcc03b92d8d9')
    add('astoria_33_31',previous/'Street.png','7c95852f1ec3f83f68d8ae5da327365b6e7185154605f5bd9cfe659b0638aff8')
    receipts={d['id']:d['sha256'] for d in json.loads((HERE/'pilots/receipts.json').read_bytes())}
    for area,item in [('charlotte_st','bronx213'),('eastern_pkwy','bk13')]:
        add(area,qa/'references'/item,receipts[item])
    return images,add


def build(previous,qa,scores,target):
    if target.resolve().is_relative_to(ROOT) or target.exists():
        raise ValueError('Use a new private path outside the repository')
    images,add=reference_assets(previous,qa)
    report=json.loads((qa/'winter/report.json').read_bytes())
    if report['errors'] or report['index']!=json.loads((HERE/'design.json').read_bytes())['prior_index']:
        raise ValueError('Unmatched diagnostic capture')
    table={}
    with scores.open() as f:
        for row in csv.DictReader(f):
            table.setdefault(row['group']+'-'+row['mode'],{})[row['population']]=row
    for group in ['BK24','BK96','BX','BKnew']:
        for variant in ['normal','image','photoWithModels','snowOff','unlit','both','fogOff','streetsOff']:
            key=group+'-'+variant
            item=report['events'][key]
            if len(table[key])!=3 or item['year']!=2026:
                raise ValueError('Incomplete scores')
            add(key,qa/'winter'/(key+'.jpg'),item['sha256'])
    data=json.dumps(dict(images=images,table=table),separators=(',',':')).replace('<','\\u003c')
    template=(ROOT/'viewer/field.template.html').read_text()
    assert template.count('/*DATA*/')==1
    target.write_text(template.replace('/*DATA*/',data))
    print(sha(target),len(images),target.stat().st_size)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
