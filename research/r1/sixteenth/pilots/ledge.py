"""Check the optional 2017 ledge against the generator and C's independent PNG passes."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decode(base):
    meta = json.loads(base.with_suffix('.json').read_text())
    passes = {}
    for channel in ('id', 'depth', 'color'):
        path = base.with_name(base.name+'-'+channel+'.png')
        assert digest(path) == meta['sha256'][channel]
        passes[channel] = np.asarray(Image.open(path).convert('RGB')).astype('int32') @ [65536,256,1]
    assert np.array_equal(passes['id'] > 0, passes['depth'] > 0)
    return meta, passes


def xyz(frame,depth,mask):
    """Reconstruct pixel centers with distances along camera axis, in scene XYZ."""
    p = np.array(frame['projection']).reshape(4,4).T
    m = np.array(frame['matrix']).reshape(4,4).T
    j,i = np.nonzero(mask)
    z = -depth[j,i]/1000
    w = p[3,2]*z + p[3,3]
    x = ((i+.5)/360-1)*w/p[0,0]
    y = (1-(j+.5)/240)*w/p[1,1]
    return (np.linalg.inv(m) @ np.stack([x,y,z,np.ones_like(z)]))[:3]


def envelope(x,y):
    # H base from the original three box primitives, tested independently of patch triangulation.
    # Midpoints of the 3.6 m base, distinct from the plan camera center.
    u = np.abs(x-60.167)
    v = np.abs(y-72.044)
    def outside(width,end,center,leg):
        return np.maximum(np.maximum(u-width,v-end),np.minimum(v-center,leg-u))
    return np.maximum(outside(23.2,15.2,7.2,10.8),-outside(23,15,7,11))


root = Path(sys.argv[1])
result = {'app':digest(root/'pack/index.html'),'views':{}}
manifest = json.loads((root/'run.json').read_text())
assert manifest['app'] == result['app'] and not manifest['errors']
for pose in ['plan','eye','street2009865']+[s+str(i) for s in ['orbit','wide'] for i in range(0,360,30)]:
    f = root/'frames'/('bx-2017-07-01-'+pose)
    g = root/'ledge'/('bx-ledge-'+pose)
    for base in (f,g):
        assert digest(base.with_suffix('.json')) == manifest['frames'][base.name]
    old,a = decode(f)
    new,b = decode(g)
    for k in ('matrix','projection','eye','date','target','key'):
        assert old[k] == new[k]
    assert new['repaired'] and not old.get('repaired')
    original = a['id']>0
    variant = b['id']>0
    old_holes = binary_fill_holes(original) ^ original
    new_holes = binary_fill_holes(variant) ^ variant
    added = variant & ~original
    changed = (a['color'] != b['color']) | (a['depth'] != b['depth']) | (a['id'] != b['id'])
    assert not np.any(original & ~variant)
    x,y,z = xyz(new,b['depth'],changed)
    ax,ay,az = xyz(new,b['depth'],added)
    residual = []
    if new_holes.any():
        x0,y0,z0 = xyz(new,b['depth']*0,new_holes)
        x1,y1,z1 = xyz(new,b['depth']*0+1000,new_holes)
        t=(3.6-z0)/(z1-z0)
        xh,yh = x0+t*(x1-x0),y0+t*(y1-y0)
        residual = [[int(i),int(j),round(float(e*1000),3)]
                    for (j,i),e in zip(np.argwhere(new_holes),envelope(xh,yh))]
    _,_,zold = xyz(old,a['depth'],original)
    roof = zold>=20.599
    result['views'][pose] = {
        'remaining_col_row_signed_edge_mm':residual,
        'depth_changes_existing':int(((a['depth']!=b['depth'])&original).sum()),
        'old_holes':int(old_holes.sum()), 'filled':int((old_holes & added).sum()),
        'edge_added':int((added & ~old_holes).sum()), 'new_holes':int(new_holes.sum()),
        'covered_changes':int((changed & original).sum()), 'changed':int(changed.sum()),
        'max_added_abs_z_mm':round(float(np.abs(az-3.6).max(initial=0)*1000),5),
        'max_added_xy_out_mm':round(float(envelope(ax,ay).max(initial=0)*1000),5),
        'max_abs_z_mm':round(float(np.abs(z-3.6).max(initial=0)*1000),5),
        'max_xy_out_mm':round(float(envelope(x,y).max(initial=0)*1000),5),
        'roof_pixels':int(roof.sum()),'changed_roof':int(changed[original][roof].sum()),
        'pilot_sha256':digest(f.with_suffix('.json')), 'variant_sha256':digest(g.with_suffix('.json'))
    }
rows = list(result['views'].values())
result['summary'] = {k:(max if k.startswith('max_') else sum)(v[k] for v in rows)
                     for k in rows[0] if not k.endswith('sha256') and k!='remaining_col_row_signed_edge_mm'}
print(json.dumps(result['summary'],indent=2))
prev = root.parent/'b'
prior = json.loads((prev/'run.json').read_text())['frames']
preserved = 0
for name in prior:
    d = 'survey' if '-survey-' in name else 'frames'
    for kind in ('color','depth','id'):
        path = Path(d)/(name+'-'+kind+'.png')
        if (root/path).exists() and digest(prev/path)==digest(root/path):
            preserved+=1
result['prior_pngs_identical'] = preserved
result['prior_pngs_expected'] = len(prior)*3
print('Previously captured PNGs identical',preserved,len(prior)*3)
print('plan',result['views']['plan'])
print('max residual edge mm',max(abs(e) for r in rows for _,_,e in r['remaining_col_row_signed_edge_mm']))
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
