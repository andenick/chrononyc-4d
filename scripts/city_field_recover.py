"""Restore the seven-date QA stage offline from a private Field, Phases or Survey reader."""
import argparse
from base64 import b64decode
import gzip
import json
from pathlib import Path

from city_field import pinned_reader
from city_frames import REG, read, private_root, digest
from city_model import wire

PAYLOAD_SHA256 = '427a949972698bc8b929ad2f84cd76c4873818d979575eda846a9a1fcb377b7f'


def separate_phases(data, manifest):
    """Remove just the extra frames, verifying their original acquisition order and bytes."""
    pin = (REG/'phase-sources.json').read_bytes()
    source = json.loads(pin)
    qa = read(REG/'phase-qa.json')
    if (source['source_manifest'] != digest(manifest) or qa['phase_sha256'] != digest(pin)
            or source['approved'] is not False or source['public_export'] is not False
            or qa['historical_approval'] is not False or qa['public_export'] is not False):
        raise ValueError('Check private phase receipts')
    phase = data['phase']
    keys = [f'{code}/{year}' for code in phase['order'] for year in range(2010,2024,2)]
    if len(keys) != 112 or keys != list(source['frames']) or phase['layers'] != source['layers']:
        raise ValueError('Phase study inventory mismatch')
    areas = {r['code']: r['frames'] for r in data['index']}
    photos = {}
    for key in keys:
        code, year = key.split('/')
        photo = areas.get(code, {}).pop(year, None)
        if photo is None or {k:v for k,v in photo.items() if k!='src'} != source['frames'][key]:
            raise ValueError('Phase frame mismatch '+key)
        photos[key] = photo
    if digest(wire(photos).encode()) != qa['photos_sha256']:
        raise ValueError('Phase photo bytes changed')


def verify_survey(data):
    """Check the embedded map bytes, sheet metadata and notes before recovering Phases."""
    from city_survey import compose, observations

    qa = read(REG/'early-views.json')
    pin = (REG/'early-sources.json').read_bytes()
    cases = data['early']['cases']
    if (qa['sources'] != digest(pin) or qa['draft'] is not False or qa['passed'] is not True
            or qa['errors'] != [] or set(qa['captures']) != set(cases)
            or set(cases) != {row['code'] for row in data['index']}):
        raise ValueError('Check private survey receipts')
    notes = observations()
    maps = {code: case['src'] for code, case in cases.items()}
    if (data['early'] != compose(json.loads(pin), maps, notes)
            or any(qa['captures'][code]['note'] != note for code, note in notes.items())):
        raise ValueError('Survey data mismatch')


def recover(reader, dest, phases=False, survey=False):
    if phases and survey:
        raise ValueError('Select one reader type')
    base = REG/'frame-sources.json'
    manifest = base.read_bytes()
    receipt = json.loads(manifest)
    views = 'early-views.json' if survey else 'phase-views.json' if phases else 'scene-ui.json'
    data = pinned_reader(reader, views, 'html')
    if (data['field']['draft'] is not False or receipt['public_export'] is not False
            or receipt['historical_approval'] is not False or receipt['preview_only'] is not False):
        raise ValueError('Use the reviewed private build')
    if survey:
        verify_survey(data)
    if phases or survey:
        separate_phases(data, manifest)
    records = {}
    for row, source in zip(data['index'],receipt['windows'],strict=True):
        roofs = json.loads(gzip.decompress(b64decode(row.pop('vectors'),validate=True)))
        key = row['code']
        payload = [roofs,row['frames'],row['outline'],row['note']]
        if (key in records or any(row[k]!=v for k,v in source.items() if k!='frames')
                or digest(wire(payload).encode())!=source['payload_sha256']):
            raise ValueError('Payload mismatch '+key)
        # Preserve key order for byte-comparable recovery.
        values = {}
        for k,v in row.items():
            values[k]=v
            if k=='frames':
                values['roofs']=roofs
        records[key]=values
    if len(records)!=270:
        raise ValueError('Study windows missing')
    payload=wire(records).encode()
    if digest(payload)!=PAYLOAD_SHA256:
        raise ValueError('Original seven-date stage digest mismatch')
    out=private_root(dest)
    out.mkdir(parents=True,exist_ok=False)
    (out/'manifest.json').write_bytes(manifest)
    (out/'payload.json').write_bytes(payload)
    print(len(records), 'windows restored', digest(payload))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reader',type=Path)
    p.add_argument('dest',type=Path)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--phases',action='store_true',help='Use the pinned Phases reader instead of Field')
    mode.add_argument('--survey',action='store_true',help='Use the pinned Survey reader instead of Field')
    recover(**vars(p.parse_args()))
