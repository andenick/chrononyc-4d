"""Fit conservative ENU bounds to the existing pilot GLBs in a private build."""
import json
from pathlib import Path
import struct
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ZONES = {'charlotte_st':'pilot_zone_a_charlotte_st', 'eastern_pkwy':'pilot_zone_b_eastern_pkwy'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def arrays(data: bytes):
    """Decode the generator's static, tightly packed GLBs. Reject other layouts."""
    require(len(data) >= 28 and data[:4] == b'glTF', 'Bad GLB header')
    version, length, size, kind = struct.unpack_from('<III4s', data, 4)
    require(version == 2 and length == len(data) and kind == b'JSON' and
            28+size <= len(data), 'Unexpected GLB version or size')
    n, kind = struct.unpack_from('<I4s', data, 20+size)
    require(kind == b'BIN\0' and n+28+size == length, 'Unexpected GLB payload')
    doc = json.loads(data[20:20+size])
    require(doc['nodes'] == [{'mesh':0}] and len(doc['meshes']) == 1 and
            not doc.get('animations') and not doc.get('skins'), 'Unsupported transforms')

    def read(index, shape, allowed):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        require(v['buffer'] == 0 and 'byteStride' not in v and 'sparse' not in a and
                a['type'] == shape and a['componentType'] in allowed and a['count']>0,
                'Unsupported GLB accessor')
        dtype = np.dtype({5126:'<f4', 5123:'<u2', 5125:'<u4'}[a['componentType']])
        cols = {'SCALAR':1,'VEC3':3,'VEC4':4}[shape]
        count = cols*a['count']
        offset = a.get('byteOffset',0)
        start = v.get('byteOffset',0)
        require(0 <= start and 0 <= offset and offset+count*dtype.itemsize <= v['byteLength']
                and start+v['byteLength'] <= n, 'Invalid GLB range')
        return np.frombuffer(data, dtype=dtype, count=count,
                             offset=28+size+start+offset).reshape(-1,cols)

    for p in doc['meshes'][0]['primitives']:
        require(not p.get('targets') and p.get('mode',4)==4, 'Unsupported GLB primitive')
        pos = read(p['attributes']['POSITION'],'VEC3',{5126})
        indices = read(p['indices'],'SCALAR',{5123,5125}).reshape(-1,3)
        color = read(p['attributes']['COLOR_1'],'VEC4',{5126})
        require(np.isfinite(pos).all() and indices.max()<len(pos) and len(color)==len(pos),
                'Invalid GLB vertices')
        yield pos, indices, color


def measure(tile, data: bytes):
    """Return positive overflow by axis and new half-axis lengths. Preserve tile center."""
    require('transform' not in tile, 'Expected inherited ENU frame')
    box = np.asarray(tile['boundingVolume']['box'], dtype=float)
    require(box.shape == (12,) and np.isfinite(box).all() and
            (box[[4,5,6,8,9,10]]==0).all(), 'Expected axis-aligned box')
    axes = box[[3,7,11]]
    require((axes>0).all(), 'Degenerate half axes')
    xyz = np.concatenate([p for p,_,_ in arrays(data)])
    enu = xyz[:,[0,2,1]]*[1,-1,1]
    needed = np.abs(enu-box[:3]).max(axis=0)
    outside = np.maximum(0, needed-axes)
    # Round expanding half axes outward to the millimetre plus one guard millimetre.
    box[[3,7,11]] = np.where(needed>axes, (np.ceil(needed*1000)+1)/1000, axes)
    return outside, box.tolist()


def fix_private_bounds(root: Path) -> dict:
    """Validate both pilots before replacing manifests, never editing tracked or linked files."""
    root = Path(root).resolve(strict=True)
    require(not root.is_relative_to(ROOT), 'Private build must be outside the checkout')
    report, pending = {}, {}
    for slug, zone in ZONES.items():
        folder = root/'tilesets'/zone
        path = folder/'tileset.json'
        require(path.resolve() == path and not path.is_relative_to(ROOT) and
                path.stat().st_nlink == 1, 'Linked or shared tileset')
        doc = json.loads(path.read_bytes())
        children = doc['root']['children']
        expected = json.loads((ROOT/'viewer/public/tilesets'/zone/'tileset.json').read_bytes())
        require([t['extras']['building_uid'] for t in children] ==
                [t['extras']['building_uid'] for t in expected['root']['children']], 'Stale pilot')
        original_bounds = {'box':list(doc['root']['boundingVolume']['box'])}
        changed, greatest = 0, 0.0
        for tile in children:
            uid = tile['extras']['building_uid']
            uri = tile['content']['uri']
            require(uri == f'meshes/{uid}.glb' and (folder/uri).resolve() == folder/uri,
                    'Unexpected GLB reference')
            outside, box = measure(tile, (folder/uri).read_bytes())
            if outside.max()>0:
                greatest = max(greatest, float(outside.max()))
                tile['boundingVolume']['box'] = box
                changed += 1
            parent = doc['root']['boundingVolume']['box']
            for axis in range(3):
                i = 3+4*axis
                required = abs(parent[axis]-box[axis])+box[i]
                if required > parent[i]:
                    parent[i] = (np.ceil(required*1000)+1)/1000
        report[slug] = dict(checked=len(children),changed=changed,max_outside_m=round(greatest,3))
        if changed or doc['root']['boundingVolume']!=original_bounds:
            pending[path] = json.dumps(doc, indent=2, ensure_ascii=False, allow_nan=False)+'\n'
    for path, text in pending.items():
        with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False,encoding='utf8') as stream:
            stream.write(text)
        tmp = Path(stream.name)
        tmp.chmod(path.stat().st_mode & 0o777)
        tmp.replace(path)
    return report
