"""Sensitivity of absolute surface discrepancies to omitted cells and survey displacement.

The 2017 observations were already inspected. These are descriptive errors on
finite populations, never held-out validation, alignment estimates or geometry.
"""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh
from r1ac_roof import grid, SHAPE

PIN='91dc42ecc2b998170228cbc30b5562cdeb636f8d0202e580ed883e6e68dda167'


def move(field, dx):
    """A positive dx moves the sample east. No wrap or edge extrapolation."""
    result = np.full_like(field, np.nan)
    width = field.shape[1]
    if abs(dx) < width:
        result[:,max(dx,0):width+min(dx,0)] = field[:,max(-dx,0):width-max(dx,0)]
    return result


def loss(model, measured, mask):
    size = int(mask.sum())
    residual = (model-measured)[mask & np.isfinite(model) & np.isfinite(measured)]
    total = float(np.minimum(25,np.abs(residual)).sum())
    missing = size-len(residual)
    return dict(n=size, missing=missing,
                mean_m=round(float(residual.mean()),4) if len(residual) else None,
                mae_m=round(float(np.abs(residual).mean()),4) if len(residual) else None,
                clipped_mae_bounds_m=[round(total/size,4),round((total+25*missing)/size,4)] if size else None)


def report(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError('The staged model and cells must match R1AC')
    d = json.loads(raw)
    first,later,roof,inner,common = [
        np.array(d[key],float).reshape(SHAPE) for key in ('first','later','roof','interior','mask')]
    inner, common = inner.astype(bool), common.astype(bool)
    plan = sh.contains_xy(sh.Polygon(d['ring']),*grid())
    if not np.array_equal(common,inner & np.isfinite(first+later+roof+move(first,4))):
        raise ValueError('Support mismatch')
    variants = dict(mesh=roof,nominal=np.full_like(roof,20.69),
                    **{f'earlier{dx:+}':move(first,dx) for dx in [0,-1,1,-2,2,-4,4]})
    # The outer band is inside the current footprint. Report overhang separately.
    samples = dict(interior=inner, matched=common, excluded=inner & ~common,
                   edge=plan & ~inner, overhang=np.isfinite(roof) & ~plan)
    for key,group in list(samples.items()):
        for name,subset in [('low',later<=16.69),('middle',(later>16.69)&(later<=22)),
                            ('high',later>22),('unknown',~np.isfinite(later))]:
            if (group&subset).any():
                samples[key+'_'+name] = group&subset
    return dict(sha256=PIN, approval=False, public=False, clipped_loss_cap_m=25,
                samples={key:{name:loss(model,later,mask) for name,model in variants.items()}
                         for key,mask in samples.items()})


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),allow_nan=False,indent=2))
