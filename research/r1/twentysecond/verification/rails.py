"""Geometry proof for e28baf4. Read only. No source geometry or pictures redistributed."""
import json,sys,re
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image,ImageDraw
from pyproj import Transformer
from shapely import LineString,Polygon,Point,box,transform,union_all,polygons,area
from shapely.geometry import shape
from shapely.affinity import scale,translate

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'scripts'))
from r1_pilots_bounds import arrays

HEADS=(-2.3675,-.9325,.9325,2.3675)
TRACKS={
 'charlotte_st':[[0,886],[152,790],[254,721],[330,633],[395,553],[467,509],[680,490],[779,470],[870,428],[1024,305]],
 'eastern_pkwy':[[610,577],[645,577],[690,579],[735,582],[780,589],[825,598],[870,609],[922,622],[975,635],[1024,647]]}
read=lambda p: json.loads(p.read_bytes())
pin=lambda p:sha256(p.read_bytes()).hexdigest()
m=lambda v:round(float(v),4)


def route_xy(track,rect):
    west,south,east,north=rect
    return [west,north]+np.asarray(track)*[(east-west)/1024,(south-north)/1024]


def probes(line):
    return {d:line.offset_curve(d,quad_segs=32) if d else line for d in (0,-1.65,1.65,*HEADS)}


def metrics(line,rect,clip,street,splat):
    """Directed center and side probes. Round end caps are measured separately."""
    w,s,e,n=rect
    out={}
    terrain=box(*rect)
    for d,p in probes(line).items():
        p=p.intersection(terrain)
        supported=p.intersection(clip)
        out[str(d)]=dict(length=m(p.length),supported=m(supported.length),
                     roadbed=m(supported.intersection(street['roadbed']).length),
                     sidewalk=m(supported.intersection(street['sidewalk']).length),
                     curb_points=len(getattr(supported.intersection(street['curb']),'geoms',[])) or int(supported.intersects(street['curb'])))
    # Constant-color shader head support before footprint-dependent smoothing.
    heads=union_all([line.buffer(r+.055,quad_segs=48).difference(line.buffer(r-.055,quad_segs=48))
                     for r in (.9325,2.3675)]).intersection(terrain)
    inside=heads.intersection(clip)
    out['core_m2']=dict(area=m(heads.area),supported=m(inside.area),
                        roadbed=m(inside.intersection(street['roadbed']).area),
                        sidewalk=m(inside.intersection(street['sidewalk']).area))
    # The splat is a coarse illustration, not a roadbed classifier.
    pts=np.array([line.interpolate(t).coords[0] for t in np.arange(.125,line.length,.25)])
    col,row=(np.floor(((pts-[w,n])/[e-w,s-n])*512)).astype(int).clip(0,511).T
    v=splat[row,col,:]
    out['splat_GT127_samples']=dict(n=len(v),rgba=(v>127).sum(axis=0).tolist())
    return out,heads


def shadows(tiles,folder):
    # Project every non-degenerate triangle regardless of altitude. Diagnostic occlusion potential only.
    result={}
    for uid,t in tiles.items():
        parts=[]
        for pos,ind,_ in arrays((folder/t['content']['uri']).read_bytes()):
            triangles=polygons((pos[:,[0,2]]*[1,-1])[ind])
            parts.extend(triangles[area(triangles)>1.e-8])
        result[uid]=union_all(parts)
    return result


def compare(pilot,full,streets,tmp):
    slug=pilot['pilot_slug']
    folder=full/'tilesets'/pilot['r2_subdir']
    scene=full/'review'/slug/'scene.json'
    scene_records={v['id']:v for v in read(scene)['records']}
    geo=full/'data'/(slug+'_buildings.geojson')
    visits=read(geo)['features']
    folder_st=streets/(slug+'.geojson')
    meta=read(HERE.parents[1]/'ninth/streets/outputs.json')[slug]
    assert pin(folder_st)==meta['hashes'][folder_st.name]
    root=read(folder/'tileset.json')['root']
    mat=np.array(root['transform']).reshape(4,4).T
    ecef=Transformer.from_crs(4979,4978,always_xy=True)
    def xy(q):
        x,y=q.T
        xyz=np.array(ecef.transform(x,y,np.full_like(y,root['extras']['origin_wgs84'][2])))
        return (mat[:3,:3].T@(xyz-mat[:3,3,None]))[:2].T
    def convert(obj):
        return transform(shape(obj),xy)
    coord=meta['wgs84']
    proj=Transformer.from_crs(f'+proj=aeqd +lat_0={coord[1]} +lon_0={coord[0]} +datum=WGS84 +units=m',4326,always_xy=True)
    clip=Polygon(xy(np.array(proj.transform(*np.array(box(-140,-140,140,140).exterior.coords).T)).T))
    street={k:union_all([convert(r['geometry']) for r in read(folder_st)['features'] if r['properties']['kind']==k])
            for k in ('roadbed','sidewalk','curb')}
    terrain=full/pilot['terrain_meta_url']
    q=read(terrain)['enu_rect']
    rect=[q[x+'_m'] for x in ['west','south','east','north']]
    track=TRACKS[slug]
    pts=route_xy(track,rect)
    line=LineString(pts)
    maps=full/pilot['maps_manifest_url']
    info=read(maps)
    image=full/info['splatmap_url']
    splat=np.array(Image.open(image))
    assert splat.shape==(512,512,4)
    data=dict(rect=rect,xy=pts.round(5).tolist(),screen_uniform_xz=(pts*[1,-1]).round(5).tolist(),
              fallback_displacement_m=m(np.linalg.norm(pts-route_xy(track,read(scene)['prior_box']),axis=1).max()))
    data['direct'],heads=metrics(line,rect,clip,street,splat)
    data['plus20E']=metrics(translate(line,xoff=20),rect,clip,street,splat)[0]
    data['flippedNS']=metrics(scale(line,1,-1,origin=(0,(rect[1]+rect[3])/2)),rect,clip,street,splat)[0]
    tiles={t['extras']['building_uid']:t for t in root['children']}
    footprints={t['properties']['building_uid']:convert(t['geometry']) for t in visits}
    data['inventory']=dict(total=len(tiles),geo=len(footprints),records=len(scene_records),
                          missing_geo=sorted(set(tiles)-set(footprints)),missing_scene=sorted(set(tiles)-set(scene_records)),
                          ornaments=sorted(read(folder/'ornaments.json')),lamps=len(read(folder/'streetlights.json')))
    assert len(tiles)==len(root['children'])
    for key,rows in [('geo',footprints),('glb',shadows(tiles,folder)),
                     ('scene',{k:union_all([Polygon(p[0],p[1:]) for p in v['parts']])
                               for k,v in scene_records.items() if v.get('parts')})]:
        data[key]={k:dict(axis_m=m(line.intersection(p).length),head_m2=m(heads.intersection(p).area),
                          gap_m=m(heads.distance(p))) for k,p in rows.items() if heads.distance(p)<=6}
    held=set(re.findall(r'"(bldg_[^"]+)"',(ROOT/'viewer/src/scene/EvidenceHolds.ts').read_text()))
    def live(uid,yr):
        x=tiles[uid]['extras']
        assert yr<2003 or yr>=2024
        return (uid not in held and (uid!='bldg_bk_b1179_3029639' or yr>2019)
                and x['valid_from_iso']<=str(yr)+'-06-15'<=x['valid_to_iso'])
    years=[1899,1900,1916,1924,1948,1950,1951,2024]
    data['dates']={yr:dict(eligible=sum(live(k,yr) for k in tiles),
                            overlapping=[k for k,v in data['glb'].items() if live(k,yr) and v['head_m2']>0],
                            neighbors=[k for k in data['glb'] if live(k,yr)]) for yr in years}
    data['pins']={p.name:pin(p) for p in (folder/'tileset.json',scene,terrain,geo,image,maps,folder_st,
                      ROOT/'viewer/src/scene/EvidenceHolds.ts',ROOT/'viewer/src/scene/TimelineHolds.ts')}
    data['pins']['GLBs']=sha256(''.join(pin(folder/t['content']['uri']) for t in tiles.values()).encode()).hexdigest()
    return data,line,xy,clip,heads


if __name__=='__main__':
    full,streets,tmp=[Path(d).resolve() for d in sys.argv[1:]]
    assert not tmp.is_relative_to(ROOT) and not tmp.is_relative_to(full)
    assert pin(HERE/'design.json')=='23a8f71b28424ca8931cb3d693caba53c3ed235d4669a54d1493dc85ffdd4c2e'
    result=dict(public=False,accepted=False,pilots={})
    for pilot in read(full/'data/pilots_manifest.json')['pilots']:
        data,line,xy,clip,heads=compare(pilot,full,streets,tmp)
        result['pilots'][pilot['pilot_slug']]=data
    print(json.dumps(result,indent=2,allow_nan=False))
