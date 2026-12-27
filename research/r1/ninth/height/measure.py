"""Compare fixed hypotheses to first returns. No network, fitting or source edits."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from shapely import Polygon, union_all

from returns import HERE, AREAS, extract, inside, local, samples, scene, sha
import zones

sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE.parents[3]/'scripts'))
from r1_pilots_bounds import arrays

FREEZE = json.loads((HERE/'freeze.json').read_text())


def rounded(z):
    return round(float(z),4)


def stats(observed,predicted):
    e = predicted-observed
    return dict(n=len(e),h50=rounded(np.median(observed)),
                mae=rounded(np.mean(abs(e))),median_abs=rounded(np.median(abs(e))),
                p90_abs=rounded(np.percentile(abs(e),90)),bias=rounded(np.mean(e)))


def save(out, name, rows):
    with (out/(name+'.csv')).open('w',newline='') as file:
        writer = csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def surface(path,points):
    """Use highest nonvertical triangle, with no fill for uncovered returns."""
    best = np.full(len(points),-np.inf)
    vertices = []
    for pos,faces,_ in arrays(path.read_bytes()):
        xyz = pos[:,[0,2,1]]*[1,-1,1]
        vertices.append(xyz)
        for a,b,c in xyz[faces]:
            u,v = b-a,c-a
            det = u[0]*v[1]-u[1]*v[0]
            if abs(det)<1e-8:
                continue
            i = np.flatnonzero(
                (points[:,0]>=min(a[0],b[0],c[0]))&(points[:,0]<=max(a[0],b[0],c[0]))&
                (points[:,1]>=min(a[1],b[1],c[1]))&(points[:,1]<=max(a[1],b[1],c[1])))
            if not len(i):
                continue
            x,y = (points[i,:2]-a[:2]).T
            s,t = (x*v[1]-y*v[0])/det, (y*u[0]-x*u[1])/det
            valid = (s>=-1e-9)&(t>=-1e-9)&(s+t<=1+1e-9)
            z = a[2]+s*u[2]+t*v[2]
            best[i[valid]] = np.maximum(z[valid],best[i[valid]])
    return best, np.vstack(vertices)


def analyze(full, slug, layer, pts, study, scores, by_zone, bases, drums):
    meta = AREAS[slug]
    sc,row,footprint = scene(full,slug)
    p = local(pts,sc)
    g,q = samples(p,footprint)
    base = np.median(g[:,2])
    if layer=='9306':
        assert abs(study['ground']-base)<1e-6
    key = dict(area=slug,layer=layer,role='test' if layer=='4920' else 'train')
    bases.append(dict(**key,points=len(p),ground_n=len(g),roof_n=len(q),
                      navd88=rounded(base),g05=rounded(np.percentile(g[:,2],5)),
                      g95=rounded(np.percentile(g[:,2],95)),area_m2=rounded(footprint.area),
                      lines='|'.join(str(int(k)) for k in np.unique(q[:,8])),accepted=False))
    path = full/row['mesh']
    assert sha(path)==row['mesh_sha256']
    glb,verts = surface(path,q)
    model = np.full(len(q),np.nan)
    for solid in study['solids']:
        area = union_all([Polygon(t[0],t[1:]) for t in solid['parts']])
        mask = inside(q,area)
        assert not np.isfinite(model[mask]).any() and mask.any()
        model[mask] = solid['height']
        by_zone.append(dict(**key,zone=solid['name'],area_m2=rounded(area.area),
                            height=solid['height'],**stats(q[mask,2],model[mask]),accepted=False))
    assert np.isfinite(model).all()
    predictions = dict(flat=np.full(len(q),meta['flat_reference']),zones=model)
    if slug=='eastern_pkwy':
        d = FREEZE['drum']
        ceiling = verts[verts[:,2]>29.2]
        center = (ceiling.max(axis=0)+ceiling.min(axis=0))/2
        assert np.allclose(center,[*d['center'],d['height']],rtol=0,atol=.00001)
        disk = np.linalg.norm(q[:,:2]-center[:2],axis=1)<d['radius']
        # A 24-sided cap leaves a small part of the nominal disk on the beveled side.
        cap = abs(glb-d['height'])<1e-4
        assert cap.any() and np.all(disk[cap]) and np.isfinite(glb[disk]).all()
        for region,sel in [('nominal_disk',disk),('glb_cap',cap)]:
            drums.append(dict(**key,region=region,**stats(q[sel,2],glb[sel]),
                              h_max=rounded(max(q[sel,2])),above_25=int((q[sel,2]>25).sum()),
                              accepted=False))
        predictions['body'] = np.full(len(q),FREEZE['flat_library_body'])
    inset = inside(q,footprint.buffer(-1.5))
    hit = np.isfinite(glb)
    for band,mask in [('inset',inset),('edge',~inset),('whole',np.ones(len(q),dtype=bool))]:
        for label,values in {**predictions,'glb_hit':glb,'zones_on_hit':model}.items():
            index = mask & hit if label.endswith('_hit') else mask
            scores.append(dict(**key,band=band,model=label,
                               **stats(q[index,2],values[index]),missing=int(mask.sum()-index.sum()),
                               accepted=False))


def run(cache, full, out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(exist_ok=True)
    for filename,h in FREEZE['files'].items():
        assert sha(HERE/filename)==h
    for slug,h in FREEZE['scenes'].items():
        assert sha(full/'review'/slug/'scene.json')==h
    for r in json.loads((HERE/'receipts.json').read_bytes()):
        assert sha(cache/r['key'])==r['sha256']
        if r['key'].startswith('EPT'):
            srs = json.loads((cache/r['key']).read_bytes())['srs']
            assert (srs['horizontal'],srs['vertical'])==('6347','5703')
    data = dict(public=False,accepted=False,layer='9306',areas={s:zones.build(full,s) for s in AREAS})
    payload = out/'solids.json'
    payload.write_text(json.dumps(data,allow_nan=False,separators=(',',':'))+'\n')
    assert sha(payload)==FREEZE['geometry']
    scores,by_zone,bases,drums = [],[],[],[]
    for layer in ('9306','4920'):
        extract(cache,layer,out)
        if layer=='9306':
            assert sha(out/'9306.npy')==FREEZE['training']
        pts = np.load(out/(layer+'.npy'))
        for slug in AREAS:
            analyze(full,slug,layer,pts,data['areas'][slug],scores,by_zone,bases,drums)
    for name,rows in [('metrics',scores),('zones',by_zone),('coverage',bases),('drum',drums)]:
        save(out,name,rows)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
