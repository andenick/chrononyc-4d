"""Four-area review with exact source locators, independent navigation and winter controls."""
import csv
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from r1af_field import register, build
from r1ag_snow import DATA, MODES, SCENES


PLATES={
    'v107':'da315f6be65864f40c1a5731fe7e37e66408f1540a440422f10d6562d011044c',
    'w294':'e7987b2a0102e08091ae0845e714dc227c9a9ec832aa9fb72f8a670457a6cb6a',
    'pic1920_19':'99a5b9cbe551c06c7c1c3f331c28cfcd518c3574013cdbea7bf292914e054a6f',
    'witt.s30.original.jpg':'c020f0cd87791059fc8dfd8032a9a5e6417eee9196cd3c70df8bb8def4cc92c9'
}


def traces(files):
    result={}
    for p in files:
        with p.open(newline='') as f:
            for item in csv.DictReader(f):
                key=item.pop('id'),item.pop('observation')
                url=urlsplit(item['url'])
                if (url.scheme!='https' or url.netloc not in (
                        'archive.org','data.cityofnewyork.us','s-media.nyc.gov')
                        or not item['locator'].strip() or not re.fullmatch('[0-9a-f]{64}|',item['sha256'])):
                    raise ValueError(key)
                group=result.setdefault(key,[])
                if item in group:
                    raise ValueError('Duplicate locator')
                group.append(item)
    return result


def attach(reg,locators):
    locators=locators.copy()
    for area in reg.values():
        for q in area:
            for n in q['notes']:
                if n['report'].startswith('R1AG_'):
                    n['trace']=locators.pop((q['id'],n['observation']))
    if locators:
        raise ValueError('Unbound locators')
    return reg


def compact(images):
    aliases={}
    unique={}
    for key,uri in list(images.items()):
        if uri in unique:
            aliases[key]=unique[uri]
            del images[key]
        else:
            unique[uri]=key
    return aliases


def extend(qa,images,add,views):
    locators=traces(DATA.glob('*/trace.csv'))
    reg=attach(register(qa/'registry','R1AG'),locators)
    for key,pin in PLATES.items():
        if not any(t['sha256']==pin for group in locators.values() for t in group):
            raise ValueError('Missing image citation for '+key)
        add(key,qa/'references'/key,pin)
    report=json.loads((qa/'snow/report.json').read_bytes())
    if report['errors'] or not report['passed'] or report['index']!=json.loads((DATA/'design.json').read_bytes())['index']:
        raise ValueError('Unexpected snow control')
    snow=json.loads((DATA/'scores.json').read_bytes())
    for area in views.values():
        for key in area:
            month='Feb 1' if key.endswith('feb') else 'Oct 5'
            year=2024 if key.startswith('reserve') else 1996
            area[key]=f'{year} aerial · {month} simulation'
    for group,(day,depth,year) in SCENES.items():
        key='BK-'+group
        views['eastern_pkwy'][key]=f'Snow · {depth} mm · {year} aerial'
        for mode in (*MODES,'image','tag'):
            label=group+'-'+mode
            event=report['events'][label]
            if event['image']!=year or event['weather']!=snow[group]['weather']:
                raise ValueError(label)
            add(key+'-'+mode,qa/'snow'/(label+'.png'),event['sha256'])
    with (DATA/'scores.csv').open() as f:
        for row in csv.DictReader(f):
            scores=snow[row['group']]['scores'][row['mode']][row['population']]
            scores['pass']=row['passed']=='True'
            if abs(scores['correlations']['upright']-float(row['fixed']))>.0000051:
                raise ValueError('Correlation mismatch')
    return dict(register=reg,aliases=compact(images),snow=snow,plates=PLATES)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]),extend=extend)
