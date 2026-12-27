"""Stage independently frozen roof partitions only on a private R1O review copy."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FREEZE=json.loads((ROOT/'research/r1/ninth/height/freeze.json').read_bytes())
BASES={'charlotte_st':'5e870aedb2b356e6819360026450c1e3bca2a3d6a244582b33823b3181db775c','eastern_pkwy':'d615a53100236f46eb080af54eae14483aea77e17812b4ee9d079fe2587679f2'}


def stage(root,file):
    raw=file.read_bytes()
    if sha256(raw).hexdigest()!=FREEZE['geometry']:
        raise ValueError('Survey geometry mismatch')
    areas=json.loads(raw)['areas']
    prepared=[]
    for area,pin in BASES.items():
        scene=root/'review'/area/'scene.json'
        if scene.resolve().is_relative_to(ROOT) or scene.absolute()!=scene.resolve():
            raise ValueError('Use a private staged directory')
        data=scene.read_bytes()
        if sha256(data).hexdigest()!=pin:
            raise ValueError('Unexpected R1O source scene')
        doc=json.loads(data)
        doc['surveyRoof']=areas[area]
        prepared.append((scene,json.dumps(doc,ensure_ascii=False,separators=(',',':'))))
    for scene,content in prepared:
        temp=scene.with_suffix('.tmp')
        with temp.open('x') as stream:
            stream.write(content)
        temp.replace(scene)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('geometry',type=Path)
    args=parser.parse_args()
    stage(args.root,args.geometry)
