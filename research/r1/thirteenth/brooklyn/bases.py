"""Horizontal sections through each actual package geometry in local scene metres."""
import sys,json,math
from pathlib import Path
import numpy as np
from shapely import union_all,polygonize,get_parts
from shapely.geometry import LineString,Point,Polygon
from shapely.affinity import translate
HERE=Path(__file__).resolve().parent
R1=HERE.parents[1]
sys.path.insert(0,str(R1/'tenth/independent'))
sys.path.insert(0,str(R1/'tenth/pilots'))
from geometry import glb
from harness import uid,digest,footprint
def read(path):return json.loads(path.read_text())
def save(path,q):path.write_text(json.dumps(q,indent=2)+'\n')
def sections(tri,z):
    edges=[]
    for t in tri:
        row=[]
        for a,b in zip(t,t[[1,2,0]]):
            if (a[2]>z)!=(b[2]>z):
                row.append((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2].round(6))
        if row:edges.append(LineString(row))
    poly=union_all(list(polygonize(get_parts(union_all(edges))).geoms))
    return poly.simplify(.00001,preserve_topology=True)
def group(poly):
    pieces={'west':[],'east':[]}
    for a in get_parts(poly):
        assert a.is_valid
        pieces['west' if a.centroid.x < -118.806 else 'east'].append(a)
    return {k:union_all(v) for k,v in pieces.items()}
def pairs(poly):
    return [dict(id=k,parts=[[np.asarray(r.coords).round(6).tolist() for r in [a.exterior,*a.interiors]]
                  for a in get_parts(v)]) for k,v in group(poly).items()]
def load(root):
    src=root/'review/eastern_pkwy/scene.json'
    scene=read(src)
    assert digest(src)=='578f6bf4e2eb498ddf1332abbe7c800336ea8caf5bf2651b67e5f999abc81b6c'
    row=uid(scene,'3347227')
    alt=next(c['variant'] for c in scene['street']['cases'] if c['bin']=='3347227')
    ms=dict(released=dict(path=row['mesh'],sha256=row['mesh_sha256']),**{str(r['year']):r for r in row['studies']},raised=alt)
    ms['study']=ms.pop('1901')
    inv=footprint(row)
    v=np.array(inv.exterior.coords)
    ends={'west':Polygon([v[5],v[6],v[7],v[8]]),'east':Polygon([v[0],v[1],v[2],v[11]])}
    return scene,inv,ends,{k:np.concatenate(list(glb(root/q['path'],q['sha256']))) for k,q in ms.items()}
def model(root,out):
    assert not out.resolve().is_relative_to(HERE.parents[3])
    out.mkdir(parents=True,exist_ok=True)
    scene,inv,ends,meshes=load(root)
    save(out/'ends.json',pairs(union_all(list(ends.values()))))
    packaging={}
    for name,tri in meshes.items():
        print(name,flush=True)
        for cut in [.10,1.65,5.0]:
            poly=sections(tri,cut)
            print(cut,poly.area,list((k,round(v.area,3),v.centroid.wkt)for k,v in group(poly).items()))
            if cut==.1:
                # Analytic union of stepped first metre and the projecting bases.
                width=13.2-(4.3 if name=='released' else 5.334)
                expected=2*(14.2*width+(1 if name=='released' else 2)*4*1.5)
                assert abs(poly.area-expected)<.001
                if name in ['released','study']:packaging[name]=pairs(poly)
    save(out/'bases.json',packaging)
if __name__=='__main__':model(*map(Path,sys.argv[1:]))
