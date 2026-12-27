"""Independent Arch lighting checks. No registration or survey inference."""
import json, gzip, subprocess, sys, hashlib
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from shapely import polygons, area, union_all, Polygon, Point, LineString
from pyproj import Geod, Transformer
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'scripts'))
from r1_pilots_bounds import arrays
R1=HERE.parents[1]
read=lambda p: json.loads(p.read_bytes())
pin=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dec=lambda n: round(float(n),6)
xy=lambda a: np.asarray(a).round(6).tolist()


def orbital(t,lon,lat):
    """Low-order mean orbit and sidereal rotation. UTC serves as UT1."""
    d=t/86400.-10957.5
    g=np.deg2rad((357.528+.9856003*d)%360)
    angle=np.deg2rad((280.460+.9856474*d+1.915*np.sin(g)+.020*np.sin(2*g))%360)
    ob=np.deg2rad(23.439-.0000004*d)
    x,y,z=np.cos(angle),np.cos(ob)*np.sin(angle),np.sin(ob)*np.sin(angle)
    theta=np.deg2rad((280.46061837+360.98564736629*d+lon)%360)
    phi=np.deg2rad(lat)
    q=x*np.cos(theta)+y*np.sin(theta)
    return np.array([-x*np.sin(theta)+y*np.cos(theta),z*np.cos(phi)-q*np.sin(phi),q*np.cos(phi)+z*np.sin(phi)])


def angle(a,b):
    return dec(np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b))))


def project(vertices,sun,plane=(0,0,0)):
    """Along parallel rays to plane h=h0+sx*x+sy*y."""
    if sun[2]<=0:
        return None
    base,x,y=plane
    normal=np.array([-x,-y,1])
    assert sun@normal>0
    ray=(vertices@normal-base)/(sun@normal)
    return vertices[...,:2]-ray[...,None]*sun[:2]


def area_xy(triangles):
    faces=polygons(triangles)
    return union_all(faces[area(faces)>1.e-10])


def mesh(path):
    chunks=[]
    for pos,ind,rgba in arrays(path.read_bytes()):
        assert np.all(rgba[:,3]==0)
        chunks.append((pos[:,[0,2,1]]*[1,-1,1])[ind])
    return np.concatenate(chunks)


def shader_check(full):
    asset,=(full/'assets').glob('index-*.js')
    raw=asset.read_text()
    pos=raw.index('vec3 procRgb')
    src=raw[raw.rindex('fragmentShader:`',0,pos)+len('fragmentShader:`'):raw.index('`',pos)]
    assert 'gl_FragColor' in src and 'procRgb *= sunLit' in src
    assert 'shadow' not in src.lower()
    return dict(bundle=asset.name,sha256=pin(asset),fragment=hashlib.sha256(src.encode()).hexdigest(),
                samplers=[s.strip().split(' ')[-1][:-1] for s in src.splitlines() if 'uniform sampler' in s])


def clock(full):
    manifest=read(full/'data/pilots_manifest.json')['pilots'][1]
    assert manifest['pilot_slug']=='eastern_pkwy'
    lon,lat=manifest['center_wgs84']
    with gzip.open(full/'data/usw00094728_daily_1869_2026.json.gz') as f:
        summer,=[p for p in json.load(f)['snapshots'] if p['year']==1924]
    result=json.loads(subprocess.check_output(['node',str(HERE/'clock.cjs')],
        input=json.dumps(dict(lat=lat,lon=lon,summer=summer)).encode()))
    assert result['revision']=='188'
    return lon,lat,result['rows']


def geometric_read(pts,sun,matrix):
    """Transform ENU to Three (east,up,-north) as in the private pilot."""
    def light(enu):
        return np.c_[enu[:,0],enu[:,2],-enu[:,1],np.ones(len(enu))]@np.array(matrix).reshape(4,4)
    original=light(pts)
    plane_xy=project(pts,sun,(-.18,0,0))
    at_plane=light(np.c_[plane_xy,np.full(len(pts),-.18)])
    difference=np.linalg.norm(original[:,:2]-at_plane[:,:2],axis=1)
    return dict(max_error_m=float(np.max(difference)*640),outside=int(np.any((original[:,:3]<0)|(original[:,:3]>1),axis=1).sum()),
                plane_outside=int(np.any((at_plane[:,:3]<0)|(at_plane[:,:3]>1),axis=1).sum()))


def silhouette(triangles,sun,base,origin,marks):
    pts=np.unique(triangles.reshape(-1,3),axis=0)
    projected=project(pts,sun,(base,0,0))
    def north_tip(p):
        return p[p[:,1]>p[:,1].max()-.01].mean(axis=0)-origin
    crown=north_tip(projected[pts[:,2]==pts[:,2].max()])
    envelope=north_tip(projected)
    # A caster support function cannot by itself identify the same physical feature on the photograph.
    outline=area_xy(project(triangles,sun,(base,0,0)))
    return dict(crown=xy(crown),north=xy(envelope),area_m2=dec(outline.area),
        fixed_crown_m=dec(np.linalg.norm(crown-marks['tip'])),relative_crown_m=dec(np.linalg.norm(crown-marks['relative_EN'])),
        fixed_distance_to_boundary_m=dec(outline.boundary.distance(Point(marks['tip']+origin))),
        fixed_inside=bool(outline.contains(Point(marks['tip']+origin))))


def compare_grids(scene,full,origin):
    """Nominal pixel bookkeeping. A coordinate transfer is not a feature ID."""
    marks=read(R1/'thirteenth/brooklyn/marks.json')['1924']
    photo=scene['images']['1924']
    w,h=photo['size']
    assert pin(full/photo['path'])==photo['sha256']
    info=read(full/'maps/eastern_pkwy/maps_manifest.json')
    registration=next(d for d in info['layers'] if d['year']==1924)['registration']
    native=info['bounds_wgs84']
    camera=read(full/'terrain/eastern_pkwy/terrain_meta.json')['enu_rect']
    bounds=np.array([camera[k+'_m'] for k in ('west','south','east','north')])
    inverse=np.vstack([registration['inverse_affine_px'],[0,0,1]])
    fwd=Transformer.from_crs(4326,3857,always_xy=True)
    x0,y0=fwd.transform(native['west'],native['north'])
    x1,y1=fwd.transform(native['east'],native['south'])
    def viewer(uv):
        return bounds[[0,3]]+uv*(bounds[[2,1]]-bounds[[0,3]])-origin
    result={}
    for role in ['west','east','tip']:
        col,row=marks[role]
        u,v=(col+.5)/w,(row+.5)/h
        def locate(frame):
            x,y,r,t=frame
            return np.array([x+u*(r-x),t-v*(t-y)])
        raw=locate(scene['box'])-origin
        mercator=locate(scene['extent'])
        source=(mercator-[x0,y0])/[x1-x0,y1-y0]
        # OpenCV affine coordinates refer to integer array centers.
        registered=(np.linalg.solve(inverse,np.r_[1024*source-.5,1])[:2]+.5)/1024
        result[role]=dict(review=xy(raw),unwarped=xy(viewer(source)),registered=xy(viewer(registered)))
    tracks={}
    for grid in result['tip']:
        end=np.array(result['tip'][grid])
        center=(np.array(result['west'][grid])+result['east'][grid])/2
        tracks[grid]=dict(midpoint=xy(center),tip=xy(end),displacement=xy(end-center))
    return dict(controls=registration['control_count'],prior_loo_m=registration['leave_one_out_rmse_m'],
                marks=result,tracks=tracks)


def run(full):
    assert pin(HERE/'design.json')=='c1c2c5b8ba1e65c5926ddbe0c41dc42831644e96220a2b315a9a83c415a756ac'
    lon,lat,rows=clock(full)
    scene=read(full/'review/eastern_pkwy/scene.json')
    item,=[b for b in scene['records'] if b['bin']=='3347227']
    origin=np.array(Polygon(item['parts'][0][0]).centroid.coords[0])
    path=full/item['mesh']
    assert pin(path)==item['mesh_sha256']
    tiles=read(full/'tilesets/pilot_zone_b_eastern_pkwy/tileset.json')
    tile,=[t for t in tiles['root']['children'] if t['extras']['building_uid']==item['id']]
    assert tile['extras']['has_hero_geometry'] and not tile['extras']['allow_shader_windows']
    geometry=mesh(path)
    pts=np.unique(geometry.reshape(-1,3),axis=0)
    ref=read(R1/'thirteenth/brooklyn/results.json')
    marks=ref['images']['1924']
    heights=pts[:,2]
    out=dict(public=False,accepted=False,lon=lon,lat=lat,base=xy(origin),top=dec(heights.max()),
             tile_height=tile['extras']['height_m'],vertices=len(pts),triangles=len(geometry),
             shader=shader_check(full),grids=compare_grids(scene,full,origin),cases={},historical={})
    files=[path,full/'review/eastern_pkwy/scene.json',full/scene['images']['1924']['path'],
           full/'maps/eastern_pkwy/maps_manifest.json',full/'terrain/eastern_pkwy/terrain_meta.json',
           full/'data/pilots_manifest.json',full/'data/usw00094728_daily_1869_2026.json.gz',
           full/'tilesets/pilot_zone_b_eastern_pkwy/tileset.json',R1/'thirteenth/brooklyn/marks.json',
           R1/'thirteenth/brooklyn/results.json',ROOT/'viewer/src/scene/SolarClock.ts',
           ROOT/'viewer/node_modules/three/build/three.cjs',HERE/'design.json',HERE/'clock.cjs']
    out['pins']={p.name:pin(p) for p in files}
    for row in rows:
        ts=row['utc']
        sun=np.array(row['xyz'])[[0,2,1]]*[1,-1,1]
        independently=orbital(ts,lon,lat)
        d=out['cases'][row['key']]=dict(solar_min=int(round(60*row['hour'])),doy=row['doy'],
            utc=datetime.fromtimestamp(ts,tz=timezone.utc).isoformat(timespec='seconds'),
            enu=xy(sun),az=dec(row['az']),elevation=dec(row['alt']),
            error_deg=angle(sun,independently),plus30_deg=angle(sun,orbital(ts+1800,lon,lat)),
            east_reversed_deg=angle(sun*[-1,1,1],independently),daylight=bool(sun[2]>0))
        if sun[2]<=0:
            assert project(pts,sun) is None
            continue
        d['three']=geometric_read(pts,sun,row['matrix'])
        d['zero']=silhouette(geometry,sun,0,origin,marks)
        d['neutral']=silhouette(geometry,sun,-.18,origin,marks)
        d['tip_translation']=xy(-sun[:2]*(heights.max()+.18)/sun[2])
        d['translation_loss_if_tile_height']=dec(np.linalg.norm(sun[:2])*(heights.max()-out['tile_height'])/sun[2])
        top=pts[heights==heights.max()]
        tilted={}
        for slope in [-.01,.01]:
            plane=(-.18-slope*origin[1],0,slope)
            tilted[str(slope)]=dec(np.linalg.norm(project(top,sun,plane)-project(top,sun,(-.18,0,0)),axis=1).max())
        d['tilt_max_shift_m']=tilted
    for survey in ['9306','4920']:
        legacy=ref['surveys'][survey]['shadow']
        # These are transfer slopes from alternate candidate casters, not measured solar angles.
        sun=np.array([*-np.array(legacy['apparent_column_slope_EN']),1.])
        q=out['historical'][survey]={}
        for k,h in [('receiver',-legacy['receiver_delta']),('neutral',-.18),('level',0)]:
            q[k]=silhouette(geometry,sun,h,origin,marks)
    return out


if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2,allow_nan=False))
