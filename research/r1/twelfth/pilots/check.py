"""Offline audit of the two private plates and height contradiction, no fitting."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from variant import arch, extract

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / (name+'.json')).read_text())


def profile(page, name, side=None):
    left, right = page['stone_roof_left'], page['stone_roof_right']
    if side:
        x, y, _ = page['front_foot_'+side]
    else:
        x = page[name][0]
        a, b = page['front_foot_left'], page['front_foot_right']
        y = np.interp(x, [a[0], b[0]], [a[1], b[1]])
    roof = np.interp(x, [left[0], right[0]], [left[1], right[1]])
    return round(float((y-page[name][1])/(y-roof)), 3)


def main(cache, base, trial):
    traces, photos = read('trace'), read('plates')
    receipts = {}
    for r in read('receipts'):
        assert r['public_export'] is False
        if r['sha256']:
            raw = (cache/r['id']).read_bytes()
            assert len(raw) == r['bytes'] and sha256(raw).hexdigest()==r['sha256']
            receipts[r['id']] = r
    assert {p['id'] for p in photos}=={'P0n41.jpg','P0n43.jpg'}
    assert json.loads((cache/'m0').read_bytes())['metadata']['date']=='1905'
    result = {}
    for p in photos:
        name = p['id']
        assert p['bin']=='3347227' and p['rights'].startswith('U.S. public domain')
        r = receipts[name]
        assert r['sha256'] == p['sha256'] and r['url'] == p['url']
        key = Path(name).stem[2:]
        page = traces[key]
        with Image.open(cache/name) as im:
            size = im.size[::-1] if p.get('rotate')==90 else im.size
            assert im.format=='JPEG' and list(size)==page['upright']
        x0,y0,x1,y1=p['box']
        assert 0<=x0<x1<=size[0] and 0<=y0<y1<=size[1]
        for k,point in page.items():
            if k not in ['upright','warning']:
                x,y,radius=point
                assert x0<x<x1 and y0<y<y1 and radius>0
        profile_data = dict(apex=profile(page,'passage_apex'), crown=profile(page,'quadriga_tip'))
        for side in ['left','right']:
            keys = ['south_group_base_', 'south_group_top_'] if key=='n41' else ['empty_support_top_', 'spring_']
            for stem in keys:
                profile_data[stem+side]=profile(page,stem+side,side)
        result[key]=profile_data
    for name, file in [('original',base), ('variant',trial)]:
        raw = file.read_bytes()
        assert sha256(raw).hexdigest()==read('variant')[name]
        _, geom = extract(raw)
        bronze = geom[arch.MAT_VERDIGRIS]['POSITION'][:,1]
        side = bronze[bronze<20]
        granite = geom[arch.MAT_GRANITE]['POSITION'][:,1]
        roof = float(granite[granite<24].max())
        assert np.isclose(roof,23.6)
        assert np.any(np.isclose(granite,15.24)) and np.any(np.isclose(granite,9.906))
        result[name]=dict(zip(['group_base','group_top','spring','apex','crown'],
                              [round(float(f)/roof,3) for f in [side.min(),side.max(),9.906,15.24,bronze.max()]]))
    print(json.dumps(dict(label='Projected image profiles vs object-space heights, descriptive only',
                          verified_responses=len(receipts), ratios=result),indent=2))


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ['cache','base','trial']:
        cli.add_argument(name,type=Path)
    main(**vars(cli.parse_args()))
