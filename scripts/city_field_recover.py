"""Restore the verified study stage from a private Field file. No network or source downloads."""
import argparse
from base64 import b64decode
import gzip
import json
from pathlib import Path

from city_field import pinned_reader
from city_frames import REG, read, private_root, digest
from city_model import wire


def recover(reader, dest):
    base = REG/'frame-sources.json'
    receipt = read(base)
    data = pinned_reader(reader, 'scene-ui.json', 'html')
    if data['field']['draft'] or receipt['public_export'] or receipt['historical_approval']:
        raise ValueError('Use the reviewed private build')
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
    out=private_root(dest)
    out.mkdir(parents=True,exist_ok=False)
    (out/'manifest.json').write_bytes(base.read_bytes())
    payload=wire(records).encode()
    (out/'payload.json').write_bytes(payload)
    print(len(records), 'windows restored', digest(payload))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reader',type=Path)
    p.add_argument('dest',type=Path)
    recover(**vars(p.parse_args()))
