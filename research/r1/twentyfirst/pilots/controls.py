"""Offline R1U. Read current axes as traps for backward projection, never fit old plates."""
import csv,hashlib,json,sys
from pathlib import Path
import numpy as np
from shapely import LineString, Point, Polygon, union_all
from pyproj import Transformer


here=Path(__file__).resolve().parent
scratch=Path(sys.argv[1])
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=scratch/'r1u-archives'
axes_path=here.parents[1]/'sixth/pilots/axes.json'
axes=read(axes_path)
picks=read(here/'picks.json')
assert sha(here/'freeze.json')=='09576f3fcde53c9f6947c1fe8e505633589e3fdf11070e886eb8f3aba384d73e'
for r in read(here/'receipts.json'):
    if r['sha256']:
        assert sha(src/r['key'])==r['sha256']
out={'axes_sha':sha(axes_path),'picks_sha':sha(here/'picks.json')}
for case in ['proposal','progress']:
    q=picks[case]
    u,v,b,c=np.asarray(q['oval'],float)
    length=np.linalg.norm(u-v)
    water=Polygon(q['water'])
    separation=water.centroid.distance(Point((u+v)/2))
    out[case]={'diameters':[length,np.linalg.norm(b-c)],'shape':round(length/np.linalg.norm(b-c),3),
               'water_center_over_length':round(separation/length,3),
               'water_area_over_squared_length':round(water.area/length**2,3)}

for slug in ['charlotte_st','eastern_pkwy']:
    folder=scratch/'r1t/d/pack/review'/slug
    scene=read(folder/'scene.json')
    assert scene['registration_accepted'] is False
    x0,y0,x1,y1=scene['box']
    a,b,c,d=scene['extent']
    transform=Transformer.from_crs(4326,scene['crs'],always_xy=True).transform
    def local(coords):
        return (np.array(transform(*np.asarray(coords).T)).T-[a,b])/[c-a,d-b]*[x1-x0,y1-y0]+[x0,y0]
    def line(key,name):
        return union_all([LineString(local(coords)) for f in axes[key]
                          if f.get('street_nm',f.get('full_street_name'))==name
                          for coords in f['the_geom']['coordinates']])
    def footprint(code):
        rec,=(r for r in scene['records'] if r.get('bin')==code)
        return union_all([Polygon(g[0],g[1:]) for g in rec['parts']])
    r=out[slug]={'scene_sha':sha(folder/'scene.json')}
    for year in ['1924','2024']:
        p=folder/(year+'.webp')
        r[year]=sha(p)
        assert r[year]==scene['images'][year]['sha256']
    w,h=scene['images']['1924']['size']
    def pixel(p,origin):
        return [x0,y1]+(np.array(p)+origin)*[(x1-x0)/w,(y0-y1)/h]
    if slug=='charlotte_st':
        boston=line('BXCS','BOSTON RD')
        park=line('BXCS','CROTONA PARK E')
        r['charlotte_between_axes_m']=round(line('BXCS','CHARLOTTE ST').intersection(park).distance(boston),3)
        r['charlotte_dcp_to_park_segment_m']=round(line('BXDC','Charlotte Street').distance(line('BXDC','Crotona Park East')),3)
        r['widths_ft']={name:sorted(set(f['streetwidt'] for f in axes['BXDC'] if f.get('street_nm')==name)) for name in ['Boston Road','Crotona Park East']}
        # Fixed segment adjacent to school, Charlotte to Suburban Place.
        road,=(f for f in axes['BXCS'] if f['full_street_name']=='CROTONA PARK E' and abs(f['the_geom']['coordinates'][0][0][0]+73.893378)<.00001)
        section=LineString(local(road['the_geom']['coordinates'][0]))
        r['school_frontage_axis_m']=round(section.length,3)
        dist=np.array([section.interpolate(i/4,normalized=True).distance(boston) for i in range(5)])
        r['centerline_spacing_m']=dist.round(3).tolist()
        parallel,=(LineString(local(c)) for f in axes['BXDC'] if f['street_nm']=='Crotona Park East'
                   for c in f['the_geom']['coordinates'] if abs(c[0][0]+73.8933768)<.00001)
        r['alternate_dcp_spacing_m']=[round(parallel.interpolate(i/4,normalized=True).distance(line('BXDC','Boston Road')),3)
                                      for i in range(5)]
        r['published_offset_m']=320*.3048
        r['sensitivity_extra_half_widths_m']={str(ft):np.round(dist-(320+ft)*.3048,3).tolist() for ft in [0,50,80]}
        tip=Point(pixel(picks['BX1924']['south_tip'],[200,0]))
        r['water_tip_to_park_road_m']=round(park.distance(tip),3)
        r['water_tip_to_school_m']=round(footprint('2009865').distance(tip),3)
    else:
        loc=lambda key:pixel(picks['BK1924'][key],[275,145])
        water=Polygon(loc('water'))
        lib=footprint('3029665')
        arch=footprint('3347227')
        r['water_area_m2']=round(water.area,2)
        r['library_gap_with_10px_dilation_m']=round(water.buffer(10*max((x1-x0)/w,(y1-y0)/h)).distance(lib),3)
        r['water_to_arch_and_oval_centers_m']=[round(water.centroid.distance(Point(loc(k))),3) for k in ('arch','oval_inner')]
        r['min_m_to_water']={k:round(water.distance(p),3) for k,p in
                              [('lib',lib),('arch',arch),('Eastern Parkway',line('BKDC','Eastern Parkway')),
                               ('Underhill',line('BKDC','Underhill Avenue')),('Flatbush',line('BKDC','Flatbush Avenue'))]}
        r['arch_pick_to_arch_center_m']=round(Point(loc('arch')).distance(arch.centroid),3)
        r['oval_inner_to_arch_center_m']=round(Point(loc('oval_inner')).distance(arch.centroid),3)
        r['absent_labels']=[name for name in ['Sackett Street','Degraw Street','Clinton Avenue','Douglas Street'] if line('BKDC',name).is_empty]
        r['present_labels']=[name for name in ['Underhill Avenue','Vanderbilt Avenue','Flatbush Avenue','Eastern Parkway'] if not line('BKDC',name).is_empty]
body=json.dumps(out,indent=2)+'\n'
if '--print' in sys.argv:
    print(body,end='')
else:
    assert body==(here/'controls.json').read_text()
    with (scratch.parent/'ChronoNYC-Program/coverage.csv').open() as f:
        ids={row['id'] for row in csv.DictReader(f)}
    with (here/'review.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(set(row['id']for row in rows))==len(rows)
    assert all(row['status']=='open' and row['id'] in ids and row['report']=='R1U_PILOTS.md' for row in rows)
    print(f'{len(rows)} open cells, references and dimensions matched.')
