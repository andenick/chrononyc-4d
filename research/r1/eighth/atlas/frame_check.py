"""Private R1H visual audit replay. Run normally with LIGHT FIRST_FRAMES FINAL_FRAMES."""
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image


MN = 'union_square'
QN = 'astoria_33_31'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(folder):
    manifest = folder / 'frames.json'
    receipt = json.loads((folder / 'browser.json').read_text())
    assert receipt['frames'] == digest(manifest)
    assert not receipt['errors'] and receipt['accepted'] is False
    rows = json.loads(manifest.read_text())
    assert len(rows) == len({f['frame'] for f in rows}) == len(list(folder.glob('*.png')))
    for f in rows:
        assert f['slug'] == folder.name and f['accepted'] is False
        assert f['sha256'] == digest(folder / f['frame'])
    assert rows[-1]['role'] == 'restored' and rows[-1]['sha256'] == rows[-2]['sha256']
    if folder.name == MN:
        high = [r for r in rows if r['view'] == 'high']
        eye = [r for r in rows if r['view'] == 'eye']
        assert len(high) == len(eye) == 48
        assert all(r['hit'] == 'context' for r in high)
        assert all(r['hit'] == '5zhs-2jue-235444-0' for r in eye)
    else:
        assert all(r['hit'] is None for r in rows)
        assert {'5zhs-2jue-212751-0','5zhs-2jue-385197-0'} <= set(rows[0]['targetIds'])
    print(folder.name, len(rows), len({r['sha256'] for r in rows}), receipt['frames'])
    return rows


def pixels(folder, frame):
    with Image.open(folder / frame['frame']) as im:
        assert im.size == (900, 560)
        return np.array(im.convert('RGB'))


def vegetation(light, altitude):
    with Path(__file__).with_name('tree_checks.csv').open() as stream:
        sample = [r for r in csv.DictReader(stream) if r['layer'] == '9306']
    assert len(sample) == 38
    covered = {MN: 0, QN: 0}
    for r in sample:
        slug = {'MN': MN, 'QN': QN}[r['area']]
        x, y = float(r['east']), float(r['north'])
        gap, tree = min((math.hypot(t[1]-x, t[2]-y), t) for t in light[slug]['trees'])
        covered[slug] += int(gap < 5)
        if slug == QN:
            assert gap < 0.001
            spread = min(4, 0.85 + 6 * max(0.07, 0.0127 * tree[3]))
            bound = 1.65 + 3.43 * spread
            reach = (float(r['h90'])-bound) / math.tan(math.radians(altitude))
            print(r['tp'], tree[0], round(bound, 3), round(reach, 2))
    assert covered == {MN: 0, QN: 9}


def main(light, first, final):
    mn = audit(final / MN)
    prior = audit(first / MN)
    qn = audit(first / QN)
    print('Distinct canvases', len({r['sha256'] for r in mn + prior + qn}))
    for i in (0, 105, 106):
        red = pixels(final / MN, mn[i])[289, 602:765, 0].astype(float)
        print('Wing red range', i, red.min(), red.max())
        if red.std():
            peak = np.argmax(np.abs(np.fft.rfft(red-red.mean()))[1:]) + 1
            print('Dominant period', round(len(red)/peak, 2))
    for i in (24, 26):
        print('Eye white pixels', i, int((pixels(first / QN, qn[i]).min(axis=2)==255).sum()))
    assert qn[90]['iso'] == '2026-07-15' and qn[90]['hour'] == 17
    vegetation(json.loads(light.read_text())['areas'], qn[90]['alt'])
    if (final / QN / 'browser.json').exists():
        revised = audit(final / QN)
        print('QN same frames', [r['sha256'] for r in qn] == [r['sha256'] for r in revised])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
