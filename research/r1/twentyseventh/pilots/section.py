"""Offline signed controls. Measurement only. Use R1Y registration and first-return protocol."""
from acquire import *
sys.path.insert(0,str(R/'twentyfifth/pilots'))
from study import Study,sources,bases,compare,ROOT,scalar
from r1_aerial import RES
from shapely.affinity import translate
from shapely.geometry import shape
import numpy as np, shapely as sh
from PIL import ImageDraw
s=Path(sys.argv[1]);cache=s.parent
assert not s.resolve().is_relative_to(ROOT)
for row in read(D/'civic.json'): assert row['http']==200 and row['sha256']==pin(s/row['id'])
for path,item in read(D/'windows.json').items():
    assert pin(s/path)==item['sha256']
    for r in item['tiles']:assert pin(cache/r['path'])==r['sha256']
for kind in ['full','pack']:assert pin(cache/'r1z/c'/kind/'index.html')==design[kind]
src=sources(cache)
for name in ('receipts','earlier'):
    for row in read(R/f'twentyfifth/pilots/{name}.json'):
        path=cache/'r1y-pilots'/row['key']
        if path.exists():
            assert pin(path)==row['sha256']
            src[row['key']]=path
sites=read(R/'twentysixth/pilots/epochs.json')['sites']
picks=read(D/'blind.json'); check=read(D/'controls.json')
out=dict(accepted=False,public=False,inputs={k:pin(D/k) for k in ['blind.json','controls.json','civic.json','windows.json','design.json']})
for site,r in sites.items():
    a=Study(cache/'r1x/viewer/pack',site[:2])
    uid=r['uid']; p=a.p[uid]
    v,u=np.indices((256,256))+.5
    def world(uv):return ((np.asarray(uv)+r['origin']-2**25)*[RES,-RES]-a.web)*a.ratio+a.origin
    def pixel(xy):return tuple(np.round(((xy-a.origin)/a.ratio+a.web)/[RES,-RES]+2**25-r['origin'],3))
    def project(g):return sh.transform(shape(g),lambda v:a.map(v[:,0],v[:,1],4326))
    box=lambda b:sh.box(*world(b[:2]),*world(b[2:]))
    x,y=world(np.stack((u,v),axis=-1)).transpose(2,0,1)
    o=out[site]={}
    if site=='BX01':
        footprints=read(ROOT/'data/processed/tier_green_pd_cc/charlotte_st_buildings.geojson')['features']
        main,=[project(g['geometry']) for g in footprints if g['properties']['bin']=='2010273']
        geoms={'mini':p,'main':main}
        for year in (1951,1996,2014,2016,2018,2020,2022,2024):
            im=Image.open(s/f'{site}-{year}.png').convert('L')
            o[year]={}
            for name,g in geoms.items():
                vals=np.asarray(im)[sh.contains_xy(g.buffer(-1),x,y)]
                o[year][name]={'n':len(vals),'p50':scalar(np.median(vals)),'under128':scalar((vals<128).mean())}
        continue
    a.shapes={}
    road=sh.union_all([project(t['the_geom']) for t in read(cache/'r1z-pilots/roadbed')])
    if site=='BK01':
        a.shapes['model']=p
        a.shapes['observed']=box(picks[site]['inner_dark_extent']['2014'])
        for year,b in {**picks[site]['inner_dark_extent'],**check[site],'pale2014':picks[site]['outer_pale_extent']['2014']}.items():
            g=box(b)
            o[year]={'meters':list(map(scalar,np.ptp(np.array(g.bounds).reshape(2,2),axis=0))),
             'edge_to_proxy':scalar(g.distance(p)),'center_to_parks':scalar(g.centroid.distance(a.park['70']))}
    else:
        points=picks[site]['marks']
        averages=world(np.mean(list(points.values()),axis=0))
        o['marks']=[list(q) for q in averages]
        o['holdout_m']={k:[scalar(z) for z in np.linalg.norm(world(st)-averages,axis=1)] for k,st in check[site].items() if st}
        for j,pt in enumerate(np.vstack([averages,world(check['dome_px'])])):
            a.shapes['search'+str(j+1)]=sh.Point(pt).buffer(3)
        a.shapes["exploratory_east"]=sh.Point(world([236,145])).buffer(3)
        bases0=bases(ROOT/'viewer/public/tilesets/pilot_zone_b_eastern_pkwy/meshes'/f'{uid}.glb')
        delta=read(R/'twentysixth/pilots/results.json')['BK01']['delta']
        for phase,dxy in [('fixed',(0,0)),('trial',delta)]:
            o[phase]={}
            for k,g in bases0.items():
                f=translate(g,*dxy)
                a.shapes[phase+k]=f
                distances=[f.distance(sh.Point(m)) for m in averages]
                o[phase][k]=dict(road_m2=scalar(f.intersection(road).area),dist_to_nearest_mark=scalar(min(distances)),nearest=int(np.argmin(distances)+1))
    a.roi=sh.union_all(list(a.shapes.values())).buffer(9)
    a.roi=sh.union_all([a.roi,translate(a.roi,20)])
    for year in [1996,2014,2016,2024]:
        im=Image.open(s/f'{site}-{year}.png')
        dr=ImageDraw.Draw(im)
        for n,g in a.shapes.items():
            if n.startswith('trial'):continue
            for part in sh.get_parts(g):
                dr.line([pixel(q) for q in part.exterior.coords],fill='#04efff' if n.startswith(('search','observed')) else '#f000dd')
        im.save(s/f'{site}-{year}-marks.png')
    for flight in ['9306','4920']:
        q=compare(a,src,flight)
        o[flight]=q
        print(site,flight,len(q['packets']),sum(v is None for v in q['packets'].values()),flush=True)
# Independent address cross-check with current geometry. No mapping of historical parcel successions.
a=Study(cache/'r1x/viewer/pack','BX')
lots={g['bbl']:project(g['the_geom']) for g in read(s/'lots')}
aps={g['bin']:g for g in read(s/'aps')}
q=out['address']={}
for g in footprints:
    r=g['properties'];b=r['bin']
    if b not in ['2117970','2010273','2010282']:continue
    fp=project(g['geometry']);tax=lots[r['bbl']]
    ap=aps.get(b)
    q[b]=dict(lot=r['bbl'],in_lot=scalar(fp.intersection(tax).area/fp.area),addr=ap['house_number']+' '+ap['street_name'] if ap else None,ap_in_lot=tax.covers(project(ap['the_geom'])) if ap else None)
q['proxy_overlap']={k:scalar(g.intersection(lots['2029660032']).area) for k,g in a.p.items() if '1565_' in k}
a=Study(cache/'r1x/viewer/pack','BK')
prior=read(R/'tenth/pilots/results.json')
for flight in ['4920','9306']:
    q=out['BK02'][flight]
    prev=np.array([a.map(*prior[flight]['C'+str(n)]['high_xy'],6347) for n in range(1,5)])
    q['dist_to_nearest_r1j_cluster_m']=[scalar(np.linalg.norm(prev-g,axis=1).min()) for g in averages]
out['sources']={}
for item in ['r1j-pilots/img4-139','r1j-pilots/img4-140','r1g-pilots/map840062mmx']:
    meta=read(cache/(item+'.jsonlog'))
    assert meta['sha256']==pin(cache/item)
    out['sources'][item]=meta
out['displays']={}
for tag in ['b','c']:
    folder=cache/'r1z'/tag/'capture'
    j=read(folder/'report.json')
    assert pin(cache/'r1z'/tag/'pack/index.html')==j['index']
    for k,uid in SITES.items():
        t=j['items'][uid]
        for mode,item in t['files'].items():
            f=folder/item['file']; assert pin(f)==j['frames'][f.name]
            im=Image.open(f).convert('RGB')
            for panel in item['panels']:
                bits=im.crop((panel['left'],panel['top'],panel['left']+panel['width'],panel['top']+panel['height']))
                ident=f"{k}-{mode}-{panel['frame']['year']}"
                out['displays'].setdefault(ident,{})[tag]=hashlib.sha256(bits.tobytes()).hexdigest()
out['inputs']['extension.json']=pin(D/'extension.json')
out['inputs']['tenth_results']=pin(R/'tenth/pilots/results.json')
out['scope']={name:read(s/name) for name in ['tax','capacity','pe','rooms']}
out['scope']['jobs']=[dict((k,v) for k,v in row.items() if k in ['bin__','job__','pre__filing_date','signoff_date','job_description']) for row in read(s/'jobs') if row['job__'] in ['200393724','200490049','201198970','240306904','201028057','200332979']]
(s/'results.json').write_text(json.dumps(out,indent=2)+'\n')
