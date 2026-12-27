"""Local A/B comparison. Read only. No renderer imports or fitting."""
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes
from shapely import Polygon, union_all


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh(path):
    raw = path.read_bytes()
    n = struct.unpack_from('<I', raw, 12)[0]
    g = json.loads(raw[20:20+n])
    assert g['nodes'] == [{'mesh': 0}]

    def read(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        off = 28+n+v.get('byteOffset', 0)+a.get('byteOffset', 0)
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]
        cols = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        assert 'byteStride' not in v
        return np.frombuffer(raw, dtype=dtype, count=cols*a['count'], offset=off).reshape(-1, cols)

    for p in g['meshes'][0]['primitives']:
        v = read(p['attributes']['POSITION'])[:, [0, 2, 1]]*[1, -1, 1]
        indices = read(p['indices']).reshape(-1, 3)
        alpha = read(p['attributes']['COLOR_1'])[:, 3]
        yield g['materials'][p['material']]['name'], v[indices], int(np.count_nonzero(alpha))


def border(polygon, camera):
    x,y,w = camera['box']
    l,b,r,t = polygon.bounds
    return round(min((l-x)*720/w+360,(x-r)*720/w+360,(b-y)*720/w+240,(y-t)*720/w+240),2)


def raster(tris, pose):
    # Each feature is entirely in front of the near plane in the poses checked.
    eye = np.array(pose['eye'])
    look = pose['target']-eye
    look /= np.linalg.norm(look)
    side = np.cross(look, [0, 0, 1])
    side /= np.linalg.norm(side)
    xyz = (tris-eye) @ np.array([side, np.cross(side, look), look]).T
    d = xyz[:, :, 2]
    assert d.min() > .1
    f = 360/np.tan(np.radians(27.5))
    xy = xyz[:, :, :2]*[f, -f]/d[:, :, None]+[360, 240]
    result = np.full((480, 720), np.inf)
    for tri, depth in zip(xy, d):
        lo = np.maximum(np.floor(tri.min(0)).astype(int), [0, 0])
        hi = np.minimum(np.ceil(tri.max(0)).astype(int), [720, 480])
        if np.any(hi <= lo):
            continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
        a = np.vstack((tri.T, [1, 1, 1]))
        if abs(np.linalg.det(a)) < 1e-8:
            continue
        w = np.linalg.inv(a) @ np.vstack([x.ravel()+.5, y.ravel()+.5, np.ones(x.size)])
        keep = w.min(0) >= 0
        ij = y.ravel()[keep], x.ravel()[keep]
        result[ij] = np.minimum(result[ij], 1/((1/depth) @ w[:, keep]))
    return result


def load(name, build, mode):
    path = root/build/mode/(name+'.json')
    assert digest(path) == runs[build][mode][name]
    record = json.loads(path.read_text())
    assert record['stable'] == 3 and record['hfov'] == 55
    arrays = {}
    for k in ['color', 'depth', 'id', 'map', 'trace']:
        img = path.with_name(name+'-'+k+'.png')
        assert digest(img) == record['sha256'][k]
        if k in ['id', 'depth']:
            arrays[k] = np.asarray(Image.open(img).convert('RGB'), dtype='int32') @ [65536, 256, 1]
    ids = arrays['id']
    assert np.array_equal(ids > 0, arrays['depth'] > 0)
    assert record['counts'] == {str(i): int(n) for i,n in zip(*np.unique(ids, return_counts=True))}
    code, = (item['code'] for item in record['rows'] if item['bin'] == bin_id)
    assert ids[240, 360] == code
    return record, ids == code, arrays['depth']/1000


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
runs = {k: json.loads((root/k/'run.json').read_text()) for k in ['a','b']}
for k, r in runs.items():
    assert not r['errors'] and digest(root/k/'pack/index.html') == r['app']
result = {'app': runs['b']['app'], 'plan': {}, 'views': {}}
result['differences_by_pass'] = {k: 0 for k in ['color','depth','id','map','trace']}
scope = [n for n in runs['a']['frames'] if n.startswith(('bx-', 'bk-'))]
assert len(scope) == 24
for name in scope:
    hashes = []
    for k in ['a', 'b']:
        frame = root/k/'frames'/(name+'.json')
        assert runs[k]['frames'][name] == digest(frame)
        sha = json.loads(frame.read_text())['sha256']
        for img in result['differences_by_pass']:
            assert digest(frame.with_name(name+'-'+img+'.png')) == sha[img]
        hashes.append(sha)
    for img in result['differences_by_pass']:
        result['differences_by_pass'][img] += int(hashes[0][img] != hashes[1][img])

for area, slug, bin_id, keys in [('bx','charlotte_st','2009865',['bxFront','bxCorner','eye']),
                                 ('bk','eastern_pkwy','3029665',['bkFront','bkWing','eye'])]:
    records = []
    for build in ['a','b']:
        sc = json.loads((root/build/'pack/review'/slug/'scene.json').read_text())
        r, = (r for r in sc['records'] if r['bin'] == bin_id)
        records.append(r)
    assert records[0]['parts'] == records[1]['parts']
    plan = union_all([Polygon(poly[0], poly[1:]) for poly in r['parts']])
    if area == 'bk':
        src, = (s for s in r['studies'] if s['year'] == 1941)
        file, sha, feature = src['path'], src['sha256'], 'bronze'
    else:
        file, sha, feature = r['mesh'], r['mesh_sha256'], 'iron'
    path = root/'b/pack'/file
    assert digest(path) == sha
    sheets = list(mesh(path))
    feature_triangles, = (tri for material,tri,_ in sheets if feature in material)
    faces = [Polygon(t[:,:2]) for _,tri,_ in sheets for t in tri]
    silhouette = union_all([p for p in faces if p.area > 1e-8])
    result['plan'][bin_id] = dict(file=file, sha256=sha, nonzero_alpha=sum(s[2] for s in sheets),
        proxy_m2=round(plan.area,2), projected_m2=round(silhouette.area,2),
        extra_m2=round((silhouette-plan).area,2), omitted_m2=round((plan-silhouette).area,2),
        iou=round((plan & silhouette).area/(plan | silhouette).area,6))
    for key in keys:
        name = f'{area}-2024-07-01-{key}'
        a, mask_a, za = load(name,'a','frames')
        b, mask_b, zb = load(name,'b','frames')
        s, mask, zs = load(name,'b','studies')
        for col in ['eye','target','matrix','projection','rows','key','area','up']:
            assert a[col] == b[col] == s[col]
        assert s['alternative'] == bin_id
        for k in ['id','color','depth']:
            assert a['sha256'][k] == b['sha256'][k]
        for k in ['map','trace']:
            assert b['sha256'][k] == s['sha256'][k]
        diag = dict(plan_margin_px_A_B=[border(plan,a),border(plan,b)],
             map_width_A_B=[a['box'][2],b['box'][2]],
             count_A_study=[int(mask_a.sum()),int(mask.sum())],
             iou=round(float((mask_a&mask).sum()/(mask_a|mask).sum()),6),
             center_A_study_m=[za[240,360],zs[240,360]],
             edge_LTRB=[int(v.sum()) for v in [mask[:,0],mask[0],mask[:,-1],mask[-1]]],
             enclosed_voids_px=int((binary_fill_holes(mask)&(zs==0)).sum()))
        z = raster(feature_triangles, s)
        visible = np.isfinite(z)
        diag[feature] = dict(covered=int(visible.sum()),
          match_2cm=int((visible & mask & (np.abs(z-zs)<=.02)).sum()),
          nearer_over_2cm=int((visible & (zs>0) & (zs<z-.02)).sum()),
          farther_or_void=int((visible & ((zs==0) | (zs>z+.02))).sum()))
        if key == 'bkFront':
            residual = zs-z
            diag[feature]['farther_10cm'] = int((residual>.1).sum())
            diag[feature]['farther_10cm_row317'] = int((residual[317]>.1).sum())
            diag[feature]['median_nearer_m'] = round(float(np.median(residual[visible & (residual<-.02)])),4)
        result['views'][name] = diag
serialized = json.dumps(result,indent=2)+'\n'
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(serialized)
else:
    assert serialized == (here/'variants.json').read_text()
print(serialized)
