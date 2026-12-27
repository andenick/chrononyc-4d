"""Private R1S pilot check. Python 3, NumPy, Pillow, pyproj. No network."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from PIL import Image
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1])
KEYS = ['bxWalk', 'bxCorner', 'bxFront', 'bkFront', 'bkWing']


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype='int32') @ [65536, 256, 1]


def spots(r, grid):
    slug = r['area']
    path = ROOT / 'r1i-streets' / (slug + '-elevation')
    meta = read(path.with_suffix('.receipt'))
    assert meta['sha256'] == sha(path)
    marks = [p for p in read(path) if p['sub_code'] == '300000']
    scene = read(ROOT / 'r1s/b/pack/review' / slug / 'scene.json')
    a, b, c, d = scene['extent']
    x0, y0, x1, y1 = scene['box']
    project = Transformer.from_crs(4326, scene['crs'], always_xy=True).transform
    eye = np.array(r['eye'][:2], float)
    axis = r['target'][:2] - eye
    axis /= np.linalg.norm(axis)
    hits, misses = [], []
    for p in marks:
        point = np.array(project(*p['the_geom']['coordinates']))
        xy = (point - [a, b]) / [c-a, d-b] * [x1-x0, y1-y0] + [x0, y0]
        u, v = np.array([axis, [-axis[1], axis[0]]]) @ (xy - eye)
        level = float(p['elevation']) * 1200 / 3937
        distance = float('inf')
        for s, left, lo, right, hi, top, n in grid:
            x, y = (u-s+1)/2, (v-left+1)/2
            if 0 <= x < 1 and 0 <= y < 1:
                z = (lo*(1-max(x,y)) + right*max(x-y,0) + hi*min(x,y) + top*max(y-x,0))/1000
                hits.append(dict(mark=p['source_id'], station=[s,left], n=n,
                                 uv=[round(u,3),round(v,3)], spot_m=round(level,3),
                                 predicted_m=round(z,3), error_m=round(z-level,3)))
                break
            distance = min(distance, np.hypot(max(0,abs(u-s)-1),max(0,abs(v-left)-1)))
        else:
            misses.append((round(distance,3),p['source_id']))
    return dict(receipt=meta, spots=len(marks), hits=hits, missed=len(misses), nearest_miss_m=min(misses))


def review(path, key, mode, old, grid):
    stem = key[:2] + '-2024-07-01-' + key
    side = path / (stem+'.json')
    r = read(side)
    assert r['terrain'] == len(grid)
    files = {kind:path/(stem+'-'+kind+'.png') for kind in r['sha256']}
    for k, f in files.items():
        assert sha(f) == r['sha256'][k]
    ids, depth = rgb(files['id']), rgb(files['depth'])
    subject = ids == r['focus']
    below = np.arange(ids.shape[0])[:,None] > np.where(subject,np.arange(ids.shape[0])[:,None],-1).max(0)
    other = below & subject.any(0) & (ids > 0) & (ids < 10000)
    ground = ids >= 10000
    inside = np.maximum.accumulate(ground,0) & np.maximum.accumulate(ground[::-1],0)[::-1]
    strip = path/(key+'-strip.png')
    out = dict(side_sha256=sha(side), color_sha256=r['sha256']['color'],
               strip_sha256=sha(strip) if strip.exists() else None,
               center_depth_mm=int(depth[240,360]), target_px=int(subject.sum()),
               below_px=int(other.sum()), earlier_below_px=old['other_px_below'],
               empty_inside_strip_px=int((inside & (ids == 0)).sum()), total_cells=len(grid),
               visible_cells=len(np.unique(ids[ground])), ground_px=int(ground.sum()))
    if mode=='survey':
        out['marks'] = spots(r,grid)
    return out


def audit():
    for row in read(HERE/'receipts.json'):
        if row['sha256']:
            assert sha(ROOT/'r1s-pilots'/row['key']) == row['sha256']
    earlier = read(HERE/'../../eighteenth/pilots/frames.json')['views']
    result = {'checks':sha(HERE/'checks.json'), 'sources':sha(HERE/'receipts.json')}
    for version in ['a','b']:
        grids = read(HERE.parent/'terrain'/(version+'.json'))
        base = ROOT/'r1s'/version
        result[version] = {'app':sha(base/'pack/index.html')}
        for key in KEYS:
            for mode in ['survey','survey-study']:
                name = key+'_'+mode
                result[version][name] = review(base/'terrain'/mode,key,mode,earlier[name],grids[key])
    changes = {}
    for key in KEYS:
        for mode in ['survey','survey-study']:
            stem = key[:2] + '-2024-07-01-' + key
            paths = [ROOT/'r1s'/version/'terrain'/mode/stem for version in ['a','b']]
            ra, rb = [read(p.with_suffix('.json')) for p in paths]
            assert all(ra[k]==rb[k] for k in ['eye','target','focus','projection'])
            i, j = [rgb(p.with_name(stem+'-id.png')) for p in paths]
            y, x = np.where((j==rb['focus']) & (i!=j))
            changes[key+'_'+mode] = dict(
                lost=int(((i==ra['focus']) & (i!=j)).sum()),
                gained=len(x), source_ids=np.unique(i[y,x]).tolist(),
                bounds=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else [])
    result['target_change'] = changes
    return json.dumps(result,indent=2)+'\n'


if __name__ == '__main__':
    body = audit()
    if '--print' in sys.argv:
        print(body,end='')
    else:
        assert body == (HERE/'audit.json').read_text()
        print('Verified pilot receipts and 20 captures.')
