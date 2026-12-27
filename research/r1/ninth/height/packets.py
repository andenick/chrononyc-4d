"""Offline cache verifier. --fetch fills missing public NOAA packets only."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re
from urllib.request import HTTPRedirectHandler, build_opener

HERE = Path(__file__).resolve().parent
BASE = 'https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/'


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def verify(folder,fetch):
    if folder.resolve().is_relative_to(HERE.parents[3]):
        raise ValueError('Use a private cache outside the checkout')
    records = json.loads((HERE/'receipts.json').read_text())
    if len(records)!=104 or sum(r['bytes'] for r in records)!=25812469:
        raise ValueError('Packet set changed')
    if fetch:
        folder.mkdir(exist_ok=True)
    for r in records:
        key = r['key']
        if not re.fullmatch(r'(EPT|H|L)(9306|4920)(?:_[0-9]+(?:-[0-9]+){3})?',key):
            raise ValueError(key)
        layer,node = key.lstrip('EPTHL').split('_') if '_' in key else (key.lstrip('EPTHL'),'0-0-0-0')
        source = 'ept.json' if key.startswith('EPT') else (
            'ept-hierarchy/'+node+'.json' if key.startswith('H') else 'ept-data/'+node+'.laz')
        if r['url']!=BASE+layer+'/'+source or r['public_export'] is not False:
            raise ValueError(key)
        path = folder/key
        missing = not path.exists()
        if missing and fetch:
            with build_opener(NoRedirects).open(r['url'],timeout=30) as response:
                data = response.read(r['bytes']+1)
        else:
            data = path.read_bytes()
        if len(data)!=r['bytes'] or hashlib.sha256(data).hexdigest()!=r['sha256']:
            raise ValueError('Packet changed '+key)
        if missing:
            with path.open('xb') as output:
                output.write(data)
    print('104 verified NOAA responses')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--fetch',action='store_true')
    options = parser.parse_args()
    verify(options.folder,options.fetch)
