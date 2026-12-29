"""Export the paired-sheet evidence and verify parity between the two offline readers."""
import argparse
import csv
from pathlib import Path
from base64 import b64decode

from city_block_sources import DATES, url
from city_field import pinned_reader
from city_frames import REG, addresses, digest, private_root, read
from city_sheets import studies, make_reader


def check(condition, diagnostic):
    if not condition:
        raise ValueError(diagnostic)


def source_hash(encoded):
    return digest(b64decode(encoded, validate=True)) if encoded else ''


def verified(path, name):
    receipt = read(REG/name)
    check(receipt.get('draft') is False and receipt.get('errors')==[] and
          receipt.get('passed') is True, name)
    return pinned_reader(path,name,'html')


def entries(full, compact):
    data = verified(full,'sheets-views.json')
    small = verified(compact,'sheets-pocket.json')
    ref = read(REG/'sheets-views.json')
    audit = read(REG/'sheets-controls.json')
    mini = read(REG/'sheets-pocket.json')
    check(audit['html']==ref['html'] and audit['passed'] and not audit['errors']
          and audit['dates']==mini['dates'], 'Reader date or warning mismatch')
    checks = {(k,d):(code,n,flag) for k,code,d,n,flag in audit['dates']}
    check(len(checks)==len(audit['dates'])==220, 'Incomplete controls')
    places = {p['code']:p for p in data['index']}
    subs = {p['code']:p for p in small['index']}
    check(len(places)==270 and len(subs)==57 and not data['atlas']['compact']
          and small['atlas']['compact'], 'Collections')
    for name in ('cards','ed','queue','eras','areas'):
        check(data['atlas'][name]==small['atlas'][name],name)
    for code, place in subs.items():
        check(place==places[code] and data['phase']['cases'][code]==small['phase']['cases'][code], code)
    cases = studies(places)
    for r,card,shot in zip(cases,data['atlas']['cards'],ref['cards'],strict=True):
        code, key = r['code'], r['key']
        place = places[code]
        check(all(card[k]==v and shot[k]==v for k,v in r.items()), key)
        for y in DATES:
            default = r['default']==y
            f = place['frames'][str(y)]
            case = data['phase']['cases'][code][str(y)]
            series = data['block']['catalog'][str(y)]
            tiles = f['tiles'] if 'tiles' in f else [url(y,place['z'],x,j) for x,j in addresses(place)]
            area,count,flag = checks.pop((key,y))
            check(area==code and count==case['outlines'], key+' plan')
            if default:
                check(shot['tile'] in tiles and shot['volumes']==case['volumes'] and f['coverage']>0, key+' default')
            yield dict(pair=key,borough=place['borough'],area=code,place=place['name'],map_title=r['title'],
                       map_group=r['group'],reference_year=r['year'],scope=r['scope'],aerial_year=y,
                       default=default,coverage=f['coverage'],plan_flag=flag,default_orbit_flag=shot['flags'] if default else '',outlines=count,volumes=case['volumes'],
                       map_url=r['url'],credit=r['credit'],file=r['file'],original_sha256=r['sha256'],
                       crop_xy_side=' '.join(map(str,r['box'])),webp_sha256=source_hash(card['src']),
                       aerial_credit='NYC OTI' if series['credit']=='NYC OTI' else 'NYC OTI and '+series['credit'],
                       aerial_license='https://creativecommons.org/licenses/by/4.0/',
                       treatment='Cropped and reduced',catalog=series['item'],aerial_sha256=source_hash(f.get('src')),
                       tile_requests=' '.join(tiles),current=place['url'],retired=place['retired_url'],
                       notes_at_default=r['reading'],limits=r['limit'],capture_sha256=shot['capture'] if default else '',
                       photo=f'#pair/{key}/{y}/photo',orbit=f'#pair/{key}/{y}/orbit',status='open')
    check(not checks,'Extra dates')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('full',type=Path)
    cli.add_argument('compact',type=Path)
    cli.add_argument('csv',type=Path)
    cli.add_argument('--rebuild',type=Path,metavar='ENGINE',help='Repackage both pinned payloads beside the CSV')
    args = cli.parse_args()
    target = private_root(args.csv)
    rows = list(entries(args.full,args.compact))
    with target.open('w',encoding='utf-8-sig',newline='') as handle:
        writer = csv.DictWriter(handle,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), digest(target.read_bytes()))
    if args.rebuild:
        for source,pin in [(args.full,'sheets-views.json'),(args.compact,'sheets-pocket.json')]:
            copy = target.parent/('replay-'+source.name)
            make_reader(verified(source,pin), args.rebuild, copy)
            check(digest(copy.read_bytes())==read(REG/pin)['html'],'Check engine or shell version')
