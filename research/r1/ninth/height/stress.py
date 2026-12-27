"""Post hoc sensitivity only. This changes no training or held-out geometry."""
from pathlib import Path
import json
import sys

import numpy as np
from shapely import Polygon, union_all

from measure import FREEZE, save, stats, rounded
from returns import AREAS, inside, local, samples, scene, sha


def run(full,out):
    assert (out/'4920.npy').is_file() and sha(out/'solids.json')==FREEZE['geometry']
    assert not out.resolve().is_relative_to(Path(__file__).resolve().parents[4])
    shapes = json.loads((out/'solids.json').read_bytes())['areas']
    control = np.load(out/'4920.npy')
    rows = []
    for slug in AREAS:
        sc,_,b = scene(full,slug)
        _,q = samples(local(control,sc),b)
        q = q[inside(q,b.buffer(-1.5))]
        # Grid stays fixed to the unshifted observations.
        cells,group = np.unique(np.floor(q[:,:2]/4),axis=0,return_inverse=True)
        group = group.ravel()
        parts = [(s['height'],union_all([Polygon(p[0],p[1:]) for p in s['parts']]))
                 for s in shapes[slug]['solids']]
        for dx,dy in [(0,0),(-.5,0),(.5,0),(0,-.5),(0,.5)]:
            shifted = q[:,:2]+[dx,dy]
            model = np.full(len(q),np.nan)
            for height,polygon in parts:
                mask = inside(shifted,polygon)
                assert not np.isfinite(model[mask]).any()
                model[mask] = height
            assert np.isfinite(model).all()
            block = np.bincount(group,weights=abs(model-q[:,2]))/np.bincount(group)
            rows.append(dict(area=slug,east=dx,north=dy,**stats(q[:,2],model),cells=len(cells),
                             cell_mae=rounded(block.mean()),cells_over_2m=int(sum(block>2)),
                             accepted=False))
    save(out,'stress',rows)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
