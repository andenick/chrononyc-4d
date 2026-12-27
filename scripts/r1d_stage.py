"""Pin private mesh reads and stage opt-in, locally positioned landmark variants."""
from pathlib import Path
import argparse
import json
from tempfile import TemporaryDirectory

from shapely.geometry import Polygon
from pyproj import Transformer
from build_dual_slice_tilesets import _geodetic_to_enu_projector, _extract_outer_ring_lonlat
from chrononyc.hero_landmarks_lod3 import build_central_library_lod3, build_soldiers_sailors_arch_lod3
from r1_candidate_audit import audit
from r1_pilots_bounds import arrays, require
from r1_review import ROOT, digest, read

BASE=ROOT/'data/processed/tier_green_pd_cc'


def variants(root, item, dest):
    uid=item['id']
    arch=item['bin']=='3347227'
    source=root/item['mesh']
    meta=read(source.parents[1]/'tileset.json')['root']['extras']
    lon,lat,rounded_height=meta['origin_wgs84']
    xy=Transformer.from_crs(4326,2263,always_xy=True).transform(lon,lat)
    to_wgs=Transformer.from_crs('EPSG:2263+6360',4979,always_xy=True,allow_ballpark=False)
    h=to_wgs.transform(*xy,meta['origin_navd88_ft'],errcheck=True)[2]
    require(round(h,3)==rounded_height,'Vertical datum mismatch')
    project=_geodetic_to_enu_projector(lon,lat,h)
    geometry=read(BASE/'surveyed_heroes.json')[item['bin']]['geometry']
    points=[project(*pair)[:2] for pair in _extract_outer_ring_lonlat(geometry)]
    if not Polygon(points).exterior.is_ccw:
        points.reverse()
    x,y,u,v=Polygon(points).bounds
    offset=(round((x+u)/2,3),round(-(y+v)/2,3))
    args=dict(offset_xz=offset,yaw_rad=read(BASE/'eastern_pkwy_dossiers.json')[uid]['yaw_rad'])
    if not arch:
        args['footprint_xz']=[(e-offset[0],-n-offset[1]) for e,n in points]
    builder=build_soldiers_sailors_arch_lod3 if arch else build_central_library_lod3
    # Check the inherited transform by reconstructing the original at its
    # actual position, before accepting any diagnostic variation.
    with TemporaryDirectory() as folder:
        original=builder(Path(folder)/'control.glb',**args)
        require(original.read_bytes()==source.read_bytes(),'Baseline transform mismatch '+uid)
    records=[]
    for year in ([1892,1898,1900,1901] if arch else [1941]):
        path=dest/f'{uid}-{year}.glb'
        opt={'study_year':year} if arch else {'portal_study':True}
        builder(path,**args,**opt)
        for _,_,color in arrays(path.read_bytes()):
            if arch:
                require((color[:,3]==0).all(),'Windows on protected arch')
        records.append(dict(year=year,path=path.relative_to(root).as_posix(),sha256=digest(path)))
    return records


def stage(root):
    root=root.resolve()
    if root.is_relative_to(ROOT) or (root/'review/studies').exists():
        raise ValueError("Use a fresh private expanded review build")
    manifest=audit(root)
    studies=root/'review/studies'
    studies.mkdir()
    scenes={}
    for slug in manifest['layers']:
        filename=root/'review'/slug/'scene.json'
        scene=read(filename)
        for r in scene['records']:
            if not r.get('mesh'):
                continue
            r['mesh_sha256']=manifest['files'][r['mesh']]
            if r.get('bin') in ('3347227','3029665'):
                r['studies']=variants(root,r,studies)
        scenes[filename]=scene
    require(len(list(studies.glob('*.glb')))==5,'Missing landmark variants')
    for filename,scene in scenes.items():
        filename.write_text(json.dumps(scene,separators=(',',':'),allow_nan=False))
    print('Verified original transforms and staged 5 study variants')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    stage(parser.parse_args().root)
