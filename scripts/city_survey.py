"""Extend the verified Phases reader with six vetted USGS sheets."""
from pathlib import Path
import argparse
from city_early_sources import PINS, SIDE, sheet_url
from city_field import pinned_reader
from city_frames import REG, ROOT, digest, private_root, read
from city_model import wire


def groups():
    windows=read(REG/'frame-sources.json')['windows']
    return {k:[r['code'] for r in windows if r['borough'] in places] for k,places in
            [('north',['Bronx']),('east',['Queens']),('west',['Manhattan','Staten Island']),('south',['Brooklyn'])]}


def observations():
    cases={}
    for key,codes in groups().items():
        values={}
        for line in (REG/f'early-{key}.txt').read_text().splitlines():
            code,note=line.split('|')
            if code in values or not 30<=len(note)<=205 or note!=note.strip():
                raise ValueError('Review reading '+code)
            values[code]=note
        if set(codes)!=set(values):
            raise ValueError(f'Check {key} notes {set(values)^set(codes)}')
        cases.update(values)
    if len(set(cases.values()))!=270:
        raise ValueError('Expect distinct observations')
    return cases


def compose(source,maps,notes):
    if (source['prior']!=digest((REG/'frame-sources.json').read_bytes()) or source['public_export'] is not False
            or source['historical_approval'] is not False or set(source['sheets'])!=set(PINS)
            or source['side']!=SIDE or len(source['frames'])!=270 or set(maps)!=set(source['frames'])):
        raise ValueError('Check source manifest')
    sheets={}
    for key,s in source['sheets'].items():
        if (s['sha256']!=PINS[key][-1] or s['url']!=sheet_url(key)
                or (s['title'],s['year'],s['survey'])!=PINS[key][1:4]):
            raise ValueError('Check sheet identity')
        sheets[key]={k:s[k] for k in ('title','survey','year','url')}
    cases={}
    for code,r in source['frames'].items():
        if digest(maps[code].encode())!=r['webp']:
            raise ValueError('Unexpected image '+code)
        parts=r['parts']
        cases[code]=dict(src=maps[code],inside=[k for k,p in parts.items() if p['inside']],
                         context=list(parts),note=notes[code] if notes else 'Visual comparison pending.')
    return dict(sheets=sheets,cases=cases,source=digest((REG/'early-sources.json').read_bytes()))


def build(reader,folder,bundle,out,draft=False):
    data=pinned_reader(reader,'phase-views.json','html')
    data['field']['draft']=draft
    data['early']=compose(read(REG/'early-sources.json'),read(private_root(folder)/'maps.json'),
                          None if draft else observations())
    if set(data['early']['cases'])!={r['code'] for r in data['index']}:
        raise ValueError('Code mismatch')
    shell=(ROOT/'viewer/city-compare.html').read_text()
    html=shell.replace('/*MODEL*/',wire(data).replace('<',r'\u003c')).replace('/*BUNDLE*/',bundle.read_text().replace('</script',r'<\/script'))
    raw=html.encode()
    if len(raw)>=64_000_000:
        raise ValueError('Too large '+str(len(raw)))
    private_root(out).write_bytes(raw)
    print(len(raw),digest(raw))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('reader','folder','bundle','out'):
        p.add_argument(name,type=Path)
    p.add_argument('--draft',action='store_true')
    build(**vars(p.parse_args()))
