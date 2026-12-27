"""Local east/north stress tests for recorded KU1297 recoveries, no survey transfer."""
import json
from pathlib import Path
from math import dist, hypot
from hashlib import sha256

import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape
from shapely.ops import transform, nearest_points

HERE = Path(__file__).resolve().parent
FT = 1200/3937


def test(sources):
    assert sha256((HERE/'station_protocol.json').read_bytes()).hexdigest() == '71361d5174887ff18c0d62b6027b388ba9a320ceb6ffc16142239116dbe09e4c'
    wall = sources['s2pi-ccum']
    assert len(wall) == 1 and wall[0]['source_id']=='19400000191.0'
    ll = wall[0]['the_geom']['coordinates'][0][::-1]
    crs = f'+proj=aeqd +datum=WGS84 +lat_0={ll[0][1]} +lon_0={ll[0][0]} +units=m'
    to_xy = Transformer.from_crs(4326,crs,always_xy=True).transform
    to_ll = Transformer.from_crs(crs,4326,always_xy=True).transform
    wall = LineString([to_xy(*pt) for pt in ll])
    wing = sources['library2'][0]['the_geom']['coordinates'][0][0]
    corner = to_xy(*wing[1])
    assert np.allclose(wing[1],[-73.967533685831,40.672518193569],rtol=0,atol=1e-10)
    curbs = [(v['source_id'], transform(to_xy,shape(v['the_geom']))) for v in sources['5xvt-8cbk']]
    slope = np.array(wall.coords[1])
    up = np.array([-slope[1],slope[0]])/np.linalg.norm(slope)
    on_wall = np.array(wall.interpolate(80*FT).coords[0])
    cases = {'A_cardinal': np.array([38.,-80.])*FT,
             'B_wall_east': on_wall + [38*FT,0],
             'C_wall_normal': on_wall + up*38*FT}
    output = dict(wall_north_end=ll[0], wing_corner=wing[1], variants={},
                  spread_m=max(dist(a,b) for a in cases.values() for b in cases.values()))
    for name,p in cases.items():
        q = Point(p)
        key,curb = min(curbs,key=lambda v:v[1].distance(q))
        near = np.array(nearest_points(curb,q)[0].coords[0])
        wall_d = wall.distance(q)/FT
        curb_d = curb.distance(q)/FT
        wing_d = dist(corner,p)/FT
        output['variants'][name] = dict(lon_lat=to_ll(*p), east_north_from_wall_end_m=p.tolist(),
            east_north_from_corner_ft=((p-corner)/FT).tolist(),curb_id=key, east_north_from_curb_ft=((p-near)/FT).tolist(),
            distance_ft=dict(curb=curb_d,wall=wall_d,wing=wing_d),
            minus_1952_ft=dict(curb=curb_d-109,wall=wall_d-40,wing=wing_d-67),
            slant_35ft_curb_minus_109_ft=hypot(curb_d,35)-109)
    return output
