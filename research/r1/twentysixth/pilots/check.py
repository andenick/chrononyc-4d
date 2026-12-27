"""Offline controls, local coordinates in metres. No georeferencing change."""
from collect import *
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,compare,sources,bases,scalar
from shapely.geometry import shape
from shapely.affinity import translate
from r1_aerial import RES
import numpy as np
import shapely as sh
from PIL import ImageDraw

pack,cache,s=map(Path,sys.argv[1:4])
assert not s.resolve().is_relative_to(R.parents[1])
for r in read(D/'civic.json'):
    assert r['http']==200 and pin(s/r['id'])==r['sha256']
facts=read(D/"findings.json")
for dataset in ("job","scenic"):
    for row in facts[dataset]:
        assert sum(row.items()<=raw.items() for raw in read(s/dataset))==1
assert sum(r["project_building_identifier"]=="X134" for r in read(s/"X134"))==facts["X134_rows"]
survey=cache/'r1i-streets/eastern_pkwy.geojson'
school=R.parents[1]/'data/processed/tier_green_pd_cc/charlotte_st_buildings.geojson'
mesh=R.parents[1]/f'viewer/public/tilesets/pilot_zone_b_eastern_pkwy/meshes/{SITES["BK02"]}.glb'
out=dict(accepted=False,public=False,hashes={f.name:pin(f) for f in [survey,school,mesh,D/'picks.json',D/'epochs.json',D/'civic.json',R/'pilots/input/nyc.json']})
v,u=np.indices((256,256))+.5
for site,r in read(D/'epochs.json')['sites'].items():
    a=Study(pack,site[:2])
    def world(uv):
        return ((np.asarray(uv)+r['origin']-2**25)*[RES,-RES]-a.web)*a.ratio+a.origin
    def pixel(xy):
        return tuple(np.round(((xy-a.origin)/a.ratio+a.web)/[RES,-RES]+2**25-r['origin'],3))
    def project(g):return sh.transform(shape(g),lambda v:a.map(v[:,0],v[:,1],4326))
    x,y=world(np.stack((u,v),axis=-1)).transpose(2,0,1)
    p=a.p[r['uid']]
    center=p.centroid
    z=out[site]=dict(center_px=pixel(center.coords[0]),scale_m_per_px=list(RES*a.ratio),samples={})
    if site=='BX01':
        other,=[project(f['geometry']) for f in read(school)['features'] if str(f['properties']['bin'])=='2010273']
        west=sh.box(center.x-28,center.y-3,center.x-22,center.y+3)
        geoms={'pilot':p.buffer(-1),'school':other.buffer(-1),'west':west}
        z.update(school_distance=scalar(p.distance(other)),west_school_intersection=scalar(other.intersection(west).area))
    if site=='BK01':
        observed=world(read(D/'picks.json')['basin_px_approx'])
        shift=np.median(observed[:3],axis=0)-center.coords[0]
        pts={'proxy':center,'parks70':a.park['70'],'east':translate(center,20),'trial':translate(center,*shift)}
        z.update(delta=list(shift),meters_to_pick={k:[scalar(g.distance(sh.Point(pt))) for pt in observed] for k,g in pts.items()})
        geoms={k:g.buffer(6) for k,g in pts.items()}
    if site=='BK02':
        orig=bases(mesh)
        geoms=orig|{'shift'+k:translate(g,*shift) for k,g in orig.items()}
        a.shapes=geoms
        a.roi=sh.union_all(list(geoms.values())).buffer(9)
        a.roi=sh.union_all([a.roi,translate(a.roi,20)])
        src=sources(cache)
        for rec in read(R/'twentyfifth/pilots/receipts.json'):
            f=cache/'r1y-pilots'/rec['key']
            if f.exists():
                assert pin(f)==rec['sha256']
                src[rec['key']]=f
        z['noaa']=compare(a,src,'9306')
    if site!='BX01':
        groups={k:sh.union_all([project(f['geometry']) for f in read(survey)['features'] if f['properties']['kind']==k]) for k in ['roadbed','curb','sidewalk']}
        for kind in ['curb','roadbed']:
            full=read(s/kind)
            assert 0<len(full)<120
            groups[kind]=sh.union_all([project(f['the_geom']) for f in full])
        scenic,=read(s/'scenic')
        groups[scenic['lp_number']]=project(scenic['the_geom'])
        z['positions']={k:dict(pixel=pixel(g.centroid.coords[0]),areas={w:scalar(t.intersection(g).area) for w,t in groups.items()},curb=scalar(g.distance(groups['curb'])),parks289=scalar(g.centroid.distance(a.park['289']))) for k,g in geoms.items()}
    strip=Image.new('RGB',(1024,256))
    for i,(year,ref) in enumerate(r['layers'].items()):
        f=s/site/(year+'.png')
        assert pin(f)==ref['sha256']
        im=Image.open(f).convert('RGB')
        draw=ImageDraw.Draw(im)
        rgb=np.asarray(im).astype(float)
        mean=rgb.mean(axis=2)
        spread=np.ptp(rgb,axis=2)
        stats=z['samples'][year]={}
        for n,(k,g) in enumerate(geoms.items()):
            mask=sh.contains_xy(g,x,y)
            if mask.any():stats[k]=dict(n=int(mask.sum()),fraction=scalar(mask.sum()*np.prod(RES*a.ratio)/g.area),pale=scalar(((mean>=160)&(spread<=35))[mask].mean()),paint=scalar((spread[mask]>=65).mean()))
            for part in sh.get_parts(g):
                draw.line([pixel(q) for q in part.exterior.coords],fill=('#f849ff' if k.startswith('shift') else '#09ffff') if site=='BK02' else ['#e41100','#03ffff','#fff900','#ec44ff'][n])
        strip.paste(im,(256*i,0))
    strip.save(s/(site+'.jpg'),quality=96)
(s/'results.json').write_text(json.dumps(out,indent=2)+'\n')
