"""Offline sensitivity check of R1F camera scores on a common source-valid mask."""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]/'scripts'))
from r1f_camera import OUT, check, digest, indices, measure

CAMERAS = HERE.parent/'native/camera.csv'
SHIFTS = {'left': (1, -24), 'right': (1, 24), 'up': (0, -24), 'down': (0, 24)}


def assemble(cache, area, tiles, year):
    """Decode the private tile cache directly. No repacking from browser windows."""
    x0, y0, x1, y1 = area['xyz18_inclusive']
    image = np.empty(((y1-y0+1)*256, (x1-x0+1)*256, 3), np.uint8)
    for x in range(x0, x1+1):
        for y in range(y0, y1+1):
            entry = tiles[year, x, y]
            path = cache/entry['path']
            check(digest(path.read_bytes()) == entry['sha256'], 'Source tile changed')
            block = cv2.imread(str(path), cv2.IMREAD_COLOR)
            check(block is not None and block.shape == (256, 256, 3), 'Invalid tile')
            a, b = (x-x0)*256, (y-y0)*256
            image[b:b+256, a:a+256] = block
    return image


def support(uv, shape, gaps):
    """Mask both dates and each moved reference, without looking at screenshot RGB."""
    u, v = uv
    valid = (u>=2) & (v>=2) & (u<shape[1]-2) & (v<shape[0]-2)
    for gap in gaps:
        axis = u if gap['axis']=='x' else v
        valid &= (axis<gap['start']-2) | (axis>=gap['end']+2)
    h = len(u)
    strip = valid.copy()
    strip[:int(.28*h)] = False
    strip[int(.76*h):] = False
    common = strip & valid[::-1]
    for axis, step in SHIFTS.values():
        common &= np.roll(valid, step, axis)
        # Discard the destination edge that a circular roll fills from the far side.
        edge = slice(0, step) if step>0 else slice(step, None)
        common.swapaxes(0, axis)[edge] = False
    check(common.sum()>75000, 'Insufficient common support')
    return strip, common


def audit(shot, original, stage, mosaics, uv, gaps):
    # Reuse the nominal geodesic projection and baseline metric definitions.
    ref, baseline, metrics = measure(shot, stage, mosaics, uv, gaps)
    check(all(float(original[k]) == float(v) for k, v in metrics.items()), shot['frame'])
    strip, mask = support(uv, mosaics[1924].shape, gaps)
    check(np.all(~baseline | strip), 'Unexpected original support')
    other = mosaics[1951 if shot['year']==1924 else 1924]
    alternate = cv2.remap(other, *uv, cv2.INTER_LINEAR)
    target = cv2.cvtColor(stage, cv2.COLOR_BGR2GRAY)[mask]
    reference = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)

    def score(img):
        value = float(np.corrcoef(target, img[mask])[0, 1])
        check(np.isfinite(value), 'Undefined correlation')
        return value

    correct = score(reference)
    controls = {key: score(np.roll(reference, step, axis))
                for key, (axis, step) in SHIFTS.items()}
    controls['flipped'] = score(reference[::-1])
    controls['wrong_year'] = score(cv2.cvtColor(alternate, cv2.COLOR_BGR2GRAY))
    strongest = max(controls, key=controls.get)
    margin = correct-controls[strongest]
    check(margin>0, 'Control won: '+shot['frame'])
    result = dict(frame=shot['frame'], original_pixels=int(baseline.sum()),
                  background_removed_original=int((strip & ~baseline).sum()),
                  common_pixels=int(mask.sum()), correlation=round(correct, 9),
                  **{k: round(v, 9) for k, v in controls.items()},
                  closest=strongest, margin=round(margin, 9), accepted=False)
    return result, (digest(baseline.tobytes()), digest(mask.tobytes()))


def run(cache, views, output):
    check(digest(CAMERAS.read_bytes())=='5a4cb92531548c4be9815297370900bf2ad218cd5447dac9e48fd837f07974eb',
          'Reference camera scores changed')
    check(digest((OUT/'review.json').read_bytes())=='adb7c6375c42b44e6c235ac83b0486c10859bb5121a4fc0485209b9b04647f93',
          'Reference seam definitions changed')
    review = json.loads((OUT/'review.json').read_text())
    raw = (OUT/'receipts.json').read_bytes()
    check(digest(raw)==review['receipt_sha256'], 'Tile receipt changed')
    receipt = json.loads(raw)
    tiles = {(r['year'], r['x'], r['y']): r for r in receipt['tiles']}
    with CAMERAS.open() as f:
        records = list(csv.DictReader(f))
    metadata = (views/'captures.json').read_bytes()
    check(digest(metadata)=='e41afda8db0ef849cf74ce923de34b20bf07df1e5a186d9e06503cfffe5c4ffb',
          'Expected the private R1F paired capture manifest')
    shots = {s['frame']: s for s in json.loads(metadata)}
    check(len(shots)==len(records)==36, 'Missing paired captures')
    images, masks, results = {}, {}, []
    for row in records:
        shot = shots[row['frame']]
        path = views/shot['frame']
        check(digest(path.read_bytes())==shot['sha256']==row['sha'], 'Capture changed')
        check(shot['accepted'] is False and row['accepted']=='False', 'Unexpected approval')
        area, year, pose = shot['area'], shot['year'], shot['pose']
        spec = receipt['areas'][area]
        if area not in images:
            images[area] = {y: assemble(cache, spec, tiles, y) for y in (1924, 1951)}
        w, h = pose['pixels']
        y0 = round(shot['canvas']['y']*pose['dpr'])
        check(shot['canvas']['x']==0 and pose['width']==shot['key'], 'Canvas geometry')
        stage = cv2.imread(str(path))[y0:y0+h, :w]
        check(stage.shape[:2]==(h, w), 'Truncated stage')
        uv = indices(pose['wgs84'], shot['key'], w, h, spec['xyz18_inclusive'][:2])
        result, pair = audit(shot, row, stage, images[area], uv, review['bands'][area]['1924'])
        key = area, shot['key'], shot['width']
        check(year not in masks.setdefault(key, {}), 'Duplicate year')
        masks[key][year] = pair
        results.append(result)
    check(len(masks)==18 and all(m[1924]==m[1951] for m in masks.values()), 'Unequal masks')
    with output.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    print('Lowest common support', min(r['common_pixels'] for r in results))
    print('Minimum score', min(r['correlation'] for r in results))
    print('Closest comparison', min(results, key=lambda r: r['margin']))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ('cache', 'views', 'output'):
        cli.add_argument(field, type=Path)
    run(**vars(cli.parse_args()))
