"""Private Bronx massing correction. This is a staging step, never a publication path."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

import numpy as np
from pyproj import Transformer
from shapely import LineString, Polygon, STRtree, constrained_delaunay_triangles, polygonize
from shapely.geometry.polygon import orient
from shapely.ops import split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
sys.path.insert(0, str(ROOT/'scripts'))
from chrononyc.architectural_grammars import GlbMeshBuilder
from chrononyc.reconstruction_policy import classify_facade_edges
from r1_pilots_bounds import arrays, ZONES, require

ZONE = ZONES['charlotte_st']
DATA = ROOT/'data/processed/tier_green_pd_cc'
PUBLIC = ROOT/'viewer/public'


def footprints(root):
    """Use the same origin height and inherited ENU frame as the packaged meshes."""
    matrix = np.array(root['transform']).reshape(4,4).T
    origin_h = root['extras']['origin_wgs84'][2]
    ecef = Transformer.from_crs(4979,4978,always_xy=True)
    features = json.loads((DATA/'charlotte_st_buildings.geojson').read_bytes())['features']
    result = {}
    for item in features:
        uid = item['properties']['building_uid']
        geom = item['geometry']
        require(geom['type']=='MultiPolygon' and len(geom['coordinates'])==1 and
                len(geom['coordinates'][0])==1, f'Unexpected geometry for {uid}')
        lon,lat = np.array(geom['coordinates'][0][0]).T
        position = np.array(ecef.transform(lon,lat,np.full_like(lat,origin_h)))
        enu = matrix[:3,:3].T @ (position-matrix[:3,3,None])
        poly = orient(Polygon(enu[:2].T))
        require(poly.is_valid and poly.area>0 and uid not in result,uid)
        result[uid] = poly
    return result


def roof(poly, height, pitched):
    """Split across an inferred ridge parallel to the longest oriented box edge."""
    if not pitched:
        return [poly],lambda point:height,height
    coords = np.array(poly.minimum_rotated_rectangle.exterior.coords)
    edges = np.diff(coords,axis=0)
    lengths = np.linalg.norm(edges,axis=1)
    axis = edges[lengths.argmax()]/lengths.max()
    normal = np.array([-axis[1],axis[0]])
    center = coords[:4].mean(axis=0)
    ridge = LineString([center-2*lengths.max()*axis,center+2*lengths.max()*axis])
    half = lengths.min()/2
    rise = min(1.5, half*.35, height*.22)
    eave = height-rise

    def elevation(point):
        return height-rise*min(1,abs(float((point-center)@normal))/half)

    pieces = list(split(poly,ridge).geoms)
    require(len(pieces)>=2 and abs(sum(g.area for g in pieces)-poly.area)<1e-5,'Bad ridge cut')
    return pieces,elevation,eave


def build(path, poly, neighbors, ex, dossier):
    """Place wall vertices on the actual exterior. The roof never exceeds the source height."""
    uid = ex['building_uid']
    pitched = ex['bldgclass']=='A2'
    primary, base, cap = (ex[key+'_material_id'] for key in ('primary','base','roof'))
    mb = GlbMeshBuilder(default_material=primary)
    pieces,elevation,eave = roof(poly,ex['height_m'],pitched)
    foundation = min(1.8, eave*.35)
    ring = list(poly.exterior.coords)
    labels = classify_facade_edges(ring,neighbors,dossier.get('mappluto_proxcode'),
                                   dossier.get('mappluto_lottype'))

    def point(p,y):
        return p[0],float(y),-p[1]

    for a,b,label in zip(ring[:-1],ring[1:],labels,strict=True):
        edge = LineString([a,b])
        # A shared endpoint, short edge or uncertain attachment never justifies windows.
        clear = (label!='party_wall' and edge.length>=1.2 and
                 dossier.get('mappluto_proxcode')=='1' and
                 all(edge.distance(other)>.45 for other in neighbors))
        style = 5 if pitched and ex['allow_shader_windows'] and clear else 0
        for low,high,material,ws in ((0,foundation,base,0),(foundation,eave,primary,style)):
            mb.add_quad(point(a,low),point(b,low),point(b,high),point(a,high),
                        0,low*.3,edge.length*.3,high*.3,3,3,0,.06,ws,material_id=material)

    # Every piece has a planar roof. Use constrained triangulation for concave boundaries.
    for piece in pieces:
        patch = orient(piece)
        triangles = constrained_delaunay_triangles(patch).geoms
        require(abs(sum(t.area for t in triangles)-patch.area)<1e-6,uid)
        for triangle in triangles:
            vertices = list(orient(triangle).exterior.coords)[:3]
            mb.add_tri(*(point(p,elevation(p)) for p in vertices),
                       *((p[0]*.3,p[1]*.3) for p in vertices),3,3,0,.06,0,material_id=cap)
        if not pitched:
            continue
        coords = list(patch.exterior.coords)
        for a,b in zip(coords,coords[1:]):
            # Close only outer gable faces. The internal ridge is shared by two roof patches.
            if LineString([a,b]).interpolate(.5,normalized=True).distance(poly.boundary)>1e-6:
                continue
            za,zb = elevation(a),elevation(b)
            if zb>eave+1e-6:
                mb.add_tri(point(a,eave),point(b,eave),point(b,zb),
                           (0,0),(1,0),(1,1),3,3,0,.06,0,material_id=primary)
            if za>eave+1e-6:
                mb.add_tri(point(a,eave),point(b,zb),point(a,za),
                           (0,0),(1,1),(0,1),3,3,0,.06,0,material_id=primary)

    assumption = 'approximate_gable' if pitched else 'approximate_flat'
    mb.write_glb(path,primary,dict(building_uid=uid,typology='private_footprint_massing',
                 roof_assumption=assumption,material_assumption='inherited, unverified',
                 structure_category=ex['structure_category'],triangles=mb.triangle_count,
                 export_allowed_public_tiles=False))
    return assumption


def decoded_base(data):
    edges = []
    for vertices,tris,color in arrays(data):
        require(np.isin(color[:,3],[0,.5]).all(),'Unexpected window style')
        for tri in tris:
            pts = vertices[tri]
            base = pts[pts[:,1]==0]
            if len(base)==2:
                edges.append(LineString(base[:,[0,2]]*[1,-1]))
    parts = list(polygonize(edges).geoms)
    require(len(parts)==1 and parts[0].is_valid,'Broken base')
    return parts[0]


def fix_private_ranches(root: Path) -> dict:
    """Replace only original live BX rebuilt meshes in an isolated, validated copy."""
    root = Path(root).resolve(strict=True)
    require(not root.is_relative_to(ROOT),'Use a new private build outside the checkout')
    folder = root/'tilesets'/ZONE
    path = folder/'tileset.json'
    require(path.resolve()==path,'Linked manifest')
    tree = json.loads(path.read_bytes())['root']
    original = json.loads((PUBLIC/'tilesets'/ZONE/'tileset.json').read_bytes())['root']
    require(tree==original,'Run this on a fresh private copy before refitting bounds')
    dossiers = json.loads((DATA/'charlotte_st_dossiers.json').read_bytes())
    polygons = footprints(tree)
    keys = list(polygons)
    index = STRtree(list(polygons.values()))
    subset = {tile['extras']['building_uid']:tile for tile in tree['children']
              if tile['extras']['condition_state']=='rebuilt' and not tile['extras']['is_curated_historical']}
    require(len(subset)==144,'Review the rebuilt population')
    pending, fitted, proofs = [],{},{}
    with tempfile.TemporaryDirectory(dir=folder) as stage:
        for uid,tile in subset.items():
            ex = tile['extras']
            dest = folder/'meshes'/f'{uid}.glb'
            require(tile['content']['uri']==f'meshes/{uid}.glb' and dest.resolve()==dest and
                    dest.stat().st_nlink==1 and ex['structure_category']=='ranch_infill_suburban',uid)
            src = polygons[uid]
            neighbors = [polygons[keys[j]] for j in index.query(src.buffer(.5)) if keys[j]!=uid]
            tmp = Path(stage)/dest.name
            assumption = build(tmp,src,neighbors,ex,dossiers[uid])
            data = tmp.read_bytes()
            fitted[uid] = decoded_base(data)
            iou = src.intersection(fitted[uid]).area/src.union(fitted[uid]).area
            error = src.hausdorff_distance(fitted[uid])
            require(iou>.9999 and error<.002,uid)
            proofs[uid] = dict(iou=round(iou,7),error_m=round(error,7),roof=assumption,
                               sha256=sha256(data).hexdigest())
            before = dest.read_bytes()
            if data!=before:
                require(before==(PUBLIC/'tilesets'/ZONE/'meshes'/dest.name).read_bytes(),
                        'Unrecognized mesh '+uid)
                pending.append((tmp,dest))
        # Compare the envelope of every rebuilt base against all other rebuilt bases.
        uids = list(fitted)
        spatial = STRtree(list(fitted.values()))
        introduced = 0
        for uid,base in fitted.items():
            for j in spatial.query(base):
                other = uids[j]
                if other<=uid:
                    continue
                delta = base.intersection(fitted[other]).area-polygons[uid].intersection(polygons[other]).area
                if delta>.01:
                    introduced += 1
        require(introduced==0,'Unexpected new overlaps')
        for tmp,dest in pending:
            tmp.replace(dest)
    return dict(checked=len(subset),changed=len(pending),introduced_overlaps=introduced,
                min_iou=min(p['iou'] for p in proofs.values()),max_error_m=max(p['error_m'] for p in proofs.values()),
                gable=sum(p['roof']=='approximate_gable' for p in proofs.values()),proofs=proofs)
