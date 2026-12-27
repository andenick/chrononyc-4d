"""Build a private four-area geometry and observation comparison. No imagery acquisition."""
from argparse import ArgumentParser
from base64 import b64encode
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely import contains_xy, union_all
from shapely.geometry import Polygon

from r1h_light import GEOD, ROOT, digest, project, require

HERE = ROOT / 'research/r1/ninth/view'
PREVIOUS = ROOT / 'research/r1/eighth/light'
RUN = json.loads((HERE/'design.json').read_bytes())
YEARS = ['1924','1951','1996','2024']


def footprint(r):
    return union_all([Polygon(p[0],p[1:]) for p in r['parts']])


def pose(sc, a, spec):
    angle, radius, elevation, aim, hfov = spec
    xy,_ = project(sc)
    lon,lat,_ = GEOD.fwd(*a['wgs84'],angle,radius)
    u,v = xy(lon,lat)
    return dict(eye=[u,v,elevation],aim=[*a['anchor'],aim],hfov=hfov,
                wgs84=[lon,lat],spec=spec)


def poses(sc, a, spec, height):
    resolved={k:pose(sc,a,v) for k,v in spec['poses'].items()}
    for k in ('high','eye'):
        if k not in a['poses']:
            continue
        original=a['poses'][k]
        require(all(original[p]==resolved[k][p] for p in ('eye','aim','hfov')),'Moved control')
    orbit=RUN['orbit']
    radius=spec['span']*orbit['radiusInSpans']
    aim=height/2
    h=aim+math.tan(math.radians(orbit['aboveHorizontal']))*radius
    for k in range(0,360,30):
        resolved[f'o{k}']=pose(sc,a,[k,radius,h,aim,orbit['hfov']])
    return resolved


def points(path, slug, sc, a, outline, out):
    raw=path.read_bytes()
    data=np.load(path,allow_pickle=False)
    require(data.ndim==2 and data.shape[1]==9 and np.isfinite(data).all(),'Bad point format')
    unproject=Transformer.from_crs(6347,4326,always_xy=True).transform
    xy,_=project(sc)
    lon,lat=unproject(data[:,0],data[:,1])
    x,y=xy(lon,lat)
    keep=(np.hypot(x-a['anchor'][0],y-a['anchor'][1])<150)&(data[:,7]==0)
    x,y,data=x[keep],y[keep],data[keep]
    ground=data[:,4]==2
    first=(data[:,4]==1)&(data[:,5]==1)
    apron=ground&contains_xy(outline.buffer(6),x,y)&~contains_xy(outline,x,y)
    require(apron.sum()>=20 and first.sum()>100,'Missing local ground or first returns '+slug)
    base=float(np.median(data[apron,2]))
    xyz=np.stack([x,y,data[:,2]-base],axis=1)
    # Store centimetres relative to the local horizontal anchor. Ground and first
    # returns occupy disjoint runs so display colors require no inference.
    order=np.concatenate([np.flatnonzero(ground),np.flatnonzero(first)])
    cm=np.rint((xyz[order]-[*a['anchor'],0])*100)
    require(np.abs(cm).max()<32767,'Point overflow')
    buf=cm.astype('<i2').tobytes()
    np.save(out/(slug+'-'+path.stem+'.npy'),xyz[first])
    metadata=dict(raw=digest(raw),sha256=digest(buf),base=round(base,5),apron=int(apron.sum()),
                  ground=int(ground.sum()),first=int(first.sum()),excluded=int((~(ground|first)).sum()))
    return {**metadata,'payload':b64encode(buf).decode()},metadata


def streetdata(path,sc):
    xy,_=project(sc)
    world=json.loads(path.read_bytes())
    features=[]
    require(world['type']=='FeatureCollection','Expected GeoJSON')
    def local(point):
        return [round(v,4) for v in xy(*point[:2])]
    for f in world['features']:
        g=f['geometry']
        k=f['properties']['kind']
        require(k in ('roadbed','sidewalk','curb','ramp','plaza','elevation'),'Unexpected plan type '+k)
        geom=g['type']
        seq=g['coordinates']
        if geom=='Point':
            paths=[[seq]]
        elif geom=='LineString':
            paths=[seq]
        elif geom=='Polygon':
            paths=seq
        else:
            raise ValueError('Unsupported geometry '+geom)
        item=dict(kind=k,paths=[[local(p) for p in line] for line in paths])
        if k=='elevation':
            require(f['properties']['subtype']=='300000','Unknown spot level type')
            item.update(ft=float(f['properties']['raw_elevation']),source_id=f['properties']['source_id'],id=f['id'])
        features.append(item)
    return features


def build(earlier, atlas, height, streets, out, preview=False, study=None):
    require(not out.resolve().is_relative_to(ROOT),'Keep private assets outside Git')
    out.mkdir(parents=True,exist_ok=True)
    old=json.loads((PREVIOUS/'checks.json').read_bytes())
    previously=(earlier/'candidate/light.json').read_bytes()
    require(digest(previously)==old['payload'],'Changed scene source')
    source=json.loads(previously)
    observations=json.loads((PREVIOUS/'observations.json').read_bytes())
    require(not source['public'] and not source['accepted'],'Unexpected state')
    frozen=json.loads((HERE.parent/'height/freeze.json').read_bytes())
    street_pins=json.loads((HERE.parent/'streets/outputs.json').read_bytes())
    for slug,detail in json.loads((HERE.parent/'streets/details.json').read_bytes()).items():
        street_pins[slug]['hashes'].update(detail['hashes'])
    if not preview:
        pin=json.loads((HERE/'inputs.json').read_bytes())
        require(not pin['public'] and not pin['accepted'] and not pin['preview'],'Invalid input pin')
        require(study and digest(study.read_bytes())==frozen['geometry'],'Study moved after freeze')
        require(digest((height/'9306.npy').read_bytes())==frozen['training'],'Training drift')
    hypotheses={}
    if study:
        info=json.loads(study.read_bytes())
        require(info['accepted'] is False and info['public'] is False and info['layer']=='9306','Unexpected draft')
        hypotheses=info['areas']
    packet=dict(accepted=False,public=False,preview=preview,areas={})
    audit=dict(accepted=False,public=False,preview=preview,prior=old['payload'],
               study=digest(study.read_bytes()) if study else None,areas={})
    for slug,spec in RUN['areas'].items():
        frame=(earlier/'full/review'/slug/'scene.json').read_bytes()
        require(digest(frame)==observations['areas'][slug]['scene'],'Area mismatch')
        sc=json.loads(frame)
        a=source['areas'][slug]
        rows=[r for r in a['records'] if r.get('bin') in spec['bins'] and r.get('height') and r.get('parts')]
        require(len(rows)==len(spec['bins']),'Missing target')
        shape=union_all([footprint(r) for r in rows])
        camera=poses(sc,a,spec,max(r['height'] for r in rows))
        item={k:a[k] for k in ('title','focus','anchor','wgs84','north','records')}
        item.update(bins=spec['bins'],poses=camera,span=spec['span'],width=a['poses']['plan']['span'],
                    photos={},surveys={},streets=[],solids=[])
        rec=dict(bin=spec['bins'],anchor=a['anchor'],wgs84=a['wgs84'],poses=camera,
                 photos={},surveys={},streets={},solids=0)
        folder=earlier/'candidate/frames'/slug
        index=(folder/'frames.json').read_bytes()
        require(digest(index)==old['areas'][slug]['index'],'Stale image list')
        for row in json.loads(index):
            if row['role']!='photo':
                continue
            pic=(folder/row['frame']).read_bytes()
            require(digest(pic)==row['sha256'],'Photo drift')
            rec['photos'][row['photo']]=row['sha256']
            item['photos'][row['photo']]=b64encode(pic).decode()
        require(sorted(item['photos'])==YEARS,'Missing unshaded dates')
        pilot=slug in ('charlotte_st','eastern_pkwy')
        parent=height if pilot else atlas
        for layer in ('9306','4920'):
            path=parent/(layer+'.npy')
            if preview and ((pilot and layer=='4920') or not path.exists()):
                continue
            if not preview:
                require(digest(path.read_bytes())==pin['areas'][slug]['surveys'][layer]['raw'],'Survey drift')
            item['surveys'][layer],rec['surveys'][layer]=points(path,slug,sc,a,shape,out)
        for ext in ('.geojson','-ramps.geojson','-plazas.geojson','-spots.geojson'):
            street=streets/(slug+ext)
            if not preview:
                require(digest(street.read_bytes())==street_pins[slug]['hashes'][street.name],'Street drift')
            if street.exists():
                item['streets'].extend(streetdata(street,sc))
                rec['streets'][street.name]=digest(street.read_bytes())
        model=hypotheses.get(slug)
        if model:
            require(abs(model['ground']-rec['surveys']['9306']['base'])<.05,'Different reference grade')
            item['solids']=model['solids']
            for solid in item['solids']:
                require(0<solid['height']<65 and footprint(solid).is_valid,'Invalid solid')
            rec['solids']=len(item['solids'])
        print(slug,len(item['streets']),rec['solids'],[(k,v['ground'],v['first'],v['base']) for k,v in rec['surveys'].items()],flush=True)
        audit['areas'][slug]=rec
        packet['areas'][slug]=item
    encoded=json.dumps(packet,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    audit.update(payload=digest(encoded),size=len(encoded))
    if not preview:
        require(audit==pin,'Private packet changed')
    (out/'packet.json').write_bytes(encoded)
    (out/'inputs.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(audit['payload'],len(encoded))


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for name in ('earlier','atlas','height','streets','out'):
        cli.add_argument(name,type=Path)
    cli.add_argument('--study',type=Path)
    cli.add_argument('--preview',action='store_true')
    build(**vars(cli.parse_args()))
