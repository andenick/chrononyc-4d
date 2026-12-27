"""Northwest eye diagnostic. Pass the private R1H pilot cache and build root."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from shapely import union_all, transform
from shapely.geometry import shape, LineString, Point, Polygon
from pyproj import Geod,Transformer

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'scripts'))
from r1_pilots_bounds import arrays


def crossings(blob, origin, direction):
    hits=set()
    for vertices, triangles, _ in arrays(blob):
        xyz = vertices[:,[0,2,1]]*[1,-1,1]
        for a,b,c in xyz[triangles]:
            system=np.column_stack([b-a,c-a,-direction])
            if abs(np.linalg.det(system))<1e-10:
                continue
            u,v,d=np.linalg.solve(system,origin-a)
            if u>=0 and v>=0 and u+v<=1 and 0<=d<=100:
                hits.add(round(float(d),4))
    return sorted(hits)


def run(raw,build):
    record=json.loads((build/'review/eastern_pkwy/scene.json').read_bytes())
    item,=[r for r in record['records'] if r.get('bin')=='3029665']
    area=union_all([Polygon(p[0],p[1:]) for p in item['parts']])
    x,y,r,t=record['box']
    a,b,c,d=record['extent']
    X,Y=area.centroid.coords[0]
    u=a+(X-x)*(c-a)/(r-x)
    v=b+(Y-y)*(d-b)/(t-y)
    lon,lat=Transformer.from_crs(record['crs'],4326,always_xy=True).transform(u,v)
    xm,ym,_=Geod(ellps='WGS84').fwd(lon,lat,315,40)
    i,j=Transformer.from_crs(4326,record['crs'],always_xy=True).transform(xm,ym)
    eye=np.array([x+(i-a)*(r-x)/(c-a),y+(j-b)*(t-y)/(d-b),1.65])
    anchor=np.array([X,Y,1.65])
    vector=(eye-anchor)/np.linalg.norm(eye-anchor)
    ray=LineString([anchor[:2],(anchor+100*vector)[:2]])
    raw_bldg,=[shape(h['the_geom']) for h in json.loads((raw/'both').read_text()) if h['bin']=='3029665']
    projection=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +ellps=WGS84 +units=m',always_xy=True)
    parcel=transform(raw_bldg,projection.transform,interleaved=False)
    ground_ray=LineString([(0,0),(-100,100)])
    ans=dict(bin=item['bin'],origin_wgs84=[lon,lat],origin=anchor.tolist(),eye=eye.tolist(),
             scene_footprint_exit=area.intersection(ray).length,scene_nearest=area.boundary.distance(Point(eye[:2])),
             footprint_exit=ground_ray.intersection(parcel).length,
             footprint_clearance=Point(-40/2**.5,40/2**.5).distance(parcel.boundary),models=[])
    for path,sha in [(item['mesh'],item['mesh_sha256']), (item['studies'][0]['path'],item['studies'][0]['sha256'])]:
        blob=(build/path).read_bytes()
        if hashlib.sha256(blob).hexdigest()!=sha:
            raise ValueError(path)
        ans['models'].append(dict(path=path,sha256=sha,
            out_1_65=crossings(blob,anchor,vector),in_1_65=crossings(blob,eye,-vector),
            out_0_05=crossings(blob,anchor-[0,0,1.6],vector)))
    return ans


if __name__=='__main__':
    print(json.dumps(run(*map(Path,sys.argv[1:])),indent=2))
