"""Pin the reviewed, privately staged pilot trees. Do not use the source cache keys."""
from pathlib import Path
import argparse
import hashlib
import json
import re

HERE = Path(__file__).resolve().parents[1]
PINS = HERE / 'viewer/src/scene/pilotPins.json'
FREEZE = HERE / 'research/r1/twentyeighth/design.json'
ZONES = {'pilot_zone_a_charlotte_st': 183, 'pilot_zone_b_eastern_pkwy': 96}


def pin(raw):
    return f'{len(raw)}:{hashlib.sha256(raw).hexdigest()}'


def index(folder, expected, root_hash):
    raw = (folder / 'tileset.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != root_hash:
        raise ValueError(f'Unreviewed root {folder.name}')
    result = {'tileset.json': pin(raw)}
    for node in json.loads(raw)['root']['children']:
        key = node['extras']['building_uid']
        path = node['content']['uri']
        if (not re.fullmatch(r'bldg_[A-Za-z0-9_]+', key) or path != f'meshes/{key}.glb'
                or path in result or node.get('children')):
            raise ValueError(f'Unexpected leaf {key}')
        mesh = (folder/path).read_bytes()
        if mesh[:8] != b'glTF\x02\0\0\0' or int.from_bytes(mesh[8:12], 'little') != len(mesh):
            raise ValueError(f'Bad GLB {key}')
        result[path] = pin(mesh)
    if len(result) != expected + 1:
        raise ValueError('Missing IDs')
    return result


def generate(root):
    freeze = json.loads(FREEZE.read_bytes())['frozen']
    data = {zone: index(root/'tilesets'/zone, count, freeze[f'd/full/tilesets/{zone}/tileset.json'])
            for zone, count in ZONES.items()}
    return json.dumps(data, indent=2, sort_keys=True)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_full', type=Path)
    parser.add_argument('--initialize', action='store_true', help='Create once from independently checked archive')
    args = parser.parse_args()
    actual = generate(args.private_full)
    if args.initialize:
        with PINS.open('x') as target:
            target.write(actual)
    if PINS.read_bytes() != actual.encode():
        raise SystemExit('Changed pilot bytes. Review differences before replacing any pins.')
    print('2 roots and 279 GLBs match the review inventory')
