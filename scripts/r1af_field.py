"""Build the private paired-season review with four additional archive cards."""
from pathlib import Path
import csv
import json
import sys
from r1ae_field import reference_assets, ROOT, sha

DATA=ROOT/'research/r1/thirtysecond'
VIEWS={
    'BK-feb':'Feb 1 · 1996 aerial','BK-oct':'Oct 5 · 1996 aerial',
    'BX-feb':'Feb 1 · 1996 aerial','BX-oct':'Oct 5 · 1996 aerial',
    'reserve-feb':'Feb 1 · 2024 closer view','reserve-oct':'Oct 5 · 2024 closer view'
}


def register(root,latest='R1AF'):
    rows={}
    by_area={}
    with (root/'matrix.csv').open() as f:
        for item in csv.DictReader(f):
            if item['status']!='open' or item['id'] in rows:
                raise ValueError('Invalid registry')
            rows[item['id']]=item
            item['notes']=[]
            by_area.setdefault(item['area'],[]).append(item)
    with (root/'observations.csv').open() as f:
        for observation in csv.DictReader(f):
            report=observation['report']
            if (observation['status']!='open' or Path(report).name!=report or
                    not (ROOT/'docs/program'/report).is_file()):
                raise ValueError(report)
            rows[observation['id']]['notes'].append(observation)
    if len(by_area)!=4 or any(len(v)!=120 for v in by_area.values()):
        raise ValueError('Incomplete matrix')
    for item in rows.values():
        if len(item['notes'])!=int(item[f'R1T_through_{latest}_observations']):
            raise ValueError(item['id'])
    return by_area


def build(qa,target,extend=None):
    if target.resolve().is_relative_to(ROOT) or target.exists():
        raise ValueError('Use a new private target outside the checkout')
    images,add=reference_assets(qa,qa)
    for key,pin in [
        ('lease895','9eeea47cfef36aa3086321ab75e1f090d58f08e5d8676f0806daf1c0efc8fca6'),
        ('west','d05d6e1e410a6ff3cf9599e0b5ccaca97b9edef130c5d4060c85a014c5314c82'),
        ('cross.png','5509ae6ca879602ff5412f111820eb9c315870d5714af6564abd113ba28ea9d2'),
        ('parks169','be9a742b12475d6415553f063e6f67285661505e332a2b37ef88943716551a93')]:
        add(key,qa/'references'/key,pin)
    report=json.loads((qa/'pairs/report.json').read_bytes())
    if report['errors'] or not report['passed'] or report['index']!=json.loads((DATA/'design.json').read_bytes())['index']:
        raise ValueError('Unexpected diagnostic build')
    table={}
    with (DATA/'scores.csv').open() as f:
        for row in csv.DictReader(f):
            table.setdefault(row['group']+'-'+row['mode'],{})[row['population']]=row
    details=json.loads((DATA/'scores.json').read_bytes())
    for group in VIEWS:
        for mode in ('normal','snowOff','photoWithModels','tag','image'):
            key=group+'-'+mode
            event=report['events'][key]
            if event['year']!=2026 or event['width']!=790 or event['height']!=710:
                raise ValueError(key)
            if mode!='tag' and (len(table[key])!=5 or event['image']!=int(table[key]['whole']['image'])):
                raise ValueError('Score mismatch')
            add(key,qa/'pairs'/(key+'.png'),event['sha256'])
    views={'eastern_pkwy':{k:v for k,v in VIEWS.items() if k.startswith('BK')},
           'charlotte_st':{k:v for k,v in VIEWS.items() if not k.startswith('BK')}}
    extra=extend(qa,images,add,views) if extend else dict(register=register(qa/'registry'))
    data=json.dumps(dict(images=images,table=table,study=details,views=views,**extra),separators=(',',':')).replace('<','\\u003c')
    template=(ROOT/'viewer/field.template.html').read_text()
    assert template.count('/*DATA*/')==1
    target.write_text(template.replace('/*DATA*/',data))
    print(sha(target),len(images),target.stat().st_size)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
