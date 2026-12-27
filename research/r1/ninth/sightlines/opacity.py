"""Compare two private render sets and check for stale point alpha on orbit views."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image


def inspect(base, area):
    directory = base / area
    meta = json.loads((directory / 'browser.json').read_bytes())
    assert not meta['errors'] and not meta['accepted']
    data = (directory / 'frames.json').read_bytes()
    assert sha256(data).hexdigest() == meta['files']['frames.json']
    records = json.loads(data)
    digests, orbit = {}, {}
    for row in records:
        frame = row['frame']
        path = directory / frame
        digests[frame] = sha256(path.read_bytes()).hexdigest()
        assert digests[frame] == row.pop('sha256') == meta['files'][frame]
        if row['role'] not in ('orbit', 'earlier') or row['mode'] != 'both':
            continue
        with Image.open(path) as im:
            colors = dict((color, count) for count, color in im.convert('RGB').getcolors(900*560))
        # Quarter sample over the dark background, allowing channel rounding.
        # This palette is a signature of this renderer and canvas size only.
        rgb = (30, 58, 66) if row['id'] == '9306' else (36, 71, 76)
        orbit[frame] = colors.get(rgb, 0)
    assert len(orbit) == 24
    return records, digests, orbit, dict(app=meta['app'], frames=sha256(data).hexdigest())


def compare(before, after, area):
    a, h0, p0, old = inspect(before, area)
    b, h1, p1, new = inspect(after, area)
    assert a == b
    changed = [r for r in a if h0[r['frame']] != h1[r['frame']]]
    assert changed and all(r['mode'] == 'both' for r in changed)
    assert min(p0.values()) == 0 and min(p1.values()) > 0
    return dict(before=old, after=new, unchanged=len(a)-len(changed),
                changes=Counter(r['role'] for r in changed),
                orbit_hits_before=sum(v > 0 for v in p0.values()),
                orbit_hits_after=sum(v > 0 for v in p1.values()),
                orbit_min_pixels=min(p1.values()))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    print(json.dumps({k:compare(root/'opacity/test', root/'test', k)
                      for k in sys.argv[2:] or ('eastern_pkwy','union_square')}, indent=2))
